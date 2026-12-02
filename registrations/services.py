from datetime import timedelta
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.utils import timezone
from accounts.permissions import require_session_access
from alerts.services import update_fill_state
from events.models import Session
from .models import Registration, TimelineEntry

ACTIVE = {Registration.Status.RESERVED, Registration.Status.CONFIRMED, Registration.Status.CHECKED_IN}
TRANSITIONS = {
    Registration.Status.RESERVED: {Registration.Status.CONFIRMED, Registration.Status.CANCELLED, Registration.Status.EXPIRED},
    Registration.Status.CONFIRMED: {Registration.Status.CHECKED_IN, Registration.Status.CANCELLED},
}

def _lock(session_id):
    return Session.objects.select_for_update().get(pk=session_id)

def _expire_locked(session, now):
    cutoff = now - timedelta(minutes=settings.RESERVATION_HOLD_MINUTES)
    stale = list(Registration.objects.filter(session=session, status=Registration.Status.RESERVED, reserved_at__lt=cutoff))
    if not stale:
        return 0
    was_full = session.occupied_count == session.capacity
    for reg in stale:
        reg.status = Registration.Status.EXPIRED
        reg.save(update_fields=['status','status_changed_at'])
        TimelineEntry.objects.create(registration=reg, kind=TimelineEntry.Kind.STATUS, old_status=Registration.Status.RESERVED, new_status=reg.status, note='Holding window elapsed')
    session.occupied_count -= len(stale)
    session.save(update_fields=['occupied_count'])
    update_fill_state(session, was_full)
    return len(stale)

def expire_session(session_id, now=None):
    with transaction.atomic():
        session = _lock(session_id)
        return _expire_locked(session, now or timezone.now())

def reserve(session_id, name, email, actor):
    email = email.strip().lower()
    name = name.strip()
    if not name or not email:
        raise ValidationError('Name and email are required.')
    with transaction.atomic():
        session = _lock(session_id)
        require_session_access(actor, session)
        if session.deleted or session.event.archived:
            raise ValidationError('This session is unavailable.')
        _expire_locked(session, timezone.now())
        if Registration.objects.filter(session=session, attendee_email=email).exists():
            raise ValidationError('This email is already registered for this session.')
        if session.occupied_count >= session.capacity:
            raise ValidationError('The session is at capacity.')
        was_full = session.occupied_count == session.capacity
        reg = Registration.objects.create(session=session, attendee_name=name, attendee_email=email)
        TimelineEntry.objects.create(registration=reg, kind=TimelineEntry.Kind.CREATED, new_status=reg.status, actor=actor)
        session.occupied_count += 1
        session.save(update_fields=['occupied_count'])
        update_fill_state(session, was_full)
        return reg

def change_status(registration_id, target, actor):
    with transaction.atomic():
        # Lock the parent first: every occupancy-changing operation follows this order.
        session_id = Registration.objects.values_list('session_id', flat=True).get(pk=registration_id)
        session = _lock(session_id)
        require_session_access(actor, session)
        _expire_locked(session, timezone.now())
        reg = Registration.objects.select_for_update().get(pk=registration_id)
        if session.deleted or session.event.archived:
            raise ValidationError('This session is unavailable.')
        if target not in TRANSITIONS.get(reg.status, set()) or target == Registration.Status.EXPIRED:
            raise ValidationError(f'Cannot move from {reg.get_status_display()} to {target}.')
        old = reg.status
        was_full = session.occupied_count == session.capacity
        reg.status = target
        reg.save(update_fields=['status','status_changed_at'])
        TimelineEntry.objects.create(registration=reg, kind=TimelineEntry.Kind.STATUS, old_status=old, new_status=target, actor=actor)
        if target == Registration.Status.CANCELLED:
            session.occupied_count -= 1
            session.save(update_fields=['occupied_count'])
            update_fill_state(session, was_full)
        return reg

def add_note(registration_id, text, actor):
    text = text.strip()
    if not text:
        raise ValidationError('Note cannot be empty.')
    with transaction.atomic():
        reg = Registration.objects.select_related('session').get(pk=registration_id)
        require_session_access(actor, reg.session)
        return TimelineEntry.objects.create(registration=reg, kind=TimelineEntry.Kind.NOTE, note=text, actor=actor)

def expire_due(now=None):
    now = now or timezone.now()
    cutoff = now - timedelta(minutes=settings.RESERVATION_HOLD_MINUTES)
    ids = list(Registration.objects.filter(status=Registration.Status.RESERVED, reserved_at__lt=cutoff).values_list('session_id', flat=True).distinct())
    return sum(expire_session(pk, now) for pk in ids)
