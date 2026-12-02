from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from accounts.permissions import is_organizer, require_organizer, require_session_access
from alerts.services import update_fill_state
from .forms import AssignmentForm, EventForm, SessionForm
from .models import Event, Session, SessionAssignment
from .selectors import visible_sessions

@login_required
def event_list(request):
    events = Event.objects.filter(archived=False) if is_organizer(request.user) else Event.objects.filter(sessions__in=visible_sessions(request.user)).distinct()
    return render(request, 'events/list.html', {'events':events, 'archived':Event.objects.filter(archived=True) if is_organizer(request.user) else []})

@login_required
def event_detail(request, pk):
    event = get_object_or_404(Event, pk=pk)
    if event.archived and not is_organizer(request.user):
        raise Http404
    sessions = visible_sessions(request.user, include_archived=True).filter(event=event)
    if not is_organizer(request.user) and not sessions.exists():
        raise PermissionDenied('You cannot view this event.')
    return render(request, 'events/detail.html', {'event':event,'sessions':sessions})

@login_required
def event_form(request, pk=None):
    require_organizer(request.user)
    event = get_object_or_404(Event, pk=pk) if pk else None
    form = EventForm(request.POST or None, instance=event)
    if request.method == 'POST' and form.is_valid():
        return redirect('event_detail', pk=form.save().pk)
    return render(request, 'events/form.html', {'form':form,'event':event})

@login_required
@require_POST
def archive_event(request, pk):
    require_organizer(request.user)
    event = get_object_or_404(Event, pk=pk)
    event.archived = not event.archived
    event.save(update_fields=['archived'])
    return redirect('event_list')

@login_required
def session_form(request, event_pk, pk=None):
    require_organizer(request.user)
    event = get_object_or_404(Event, pk=event_pk)
    session = get_object_or_404(Session, pk=pk, event=event, deleted=False) if pk else None
    form = SessionForm(request.POST or None, instance=session)
    if request.method == 'POST' and form.is_valid():
        with transaction.atomic():
            if session:
                locked = Session.objects.select_for_update().get(pk=session.pk)
                if form.cleaned_data['capacity'] < locked.occupied_count:
                    form.add_error('capacity', 'Capacity cannot be lower than occupied seats.')
                else:
                    was_full = locked.occupied_count == locked.capacity
                    for field in ['title','starts_at','duration_minutes','location','capacity']:
                        setattr(locked, field, form.cleaned_data[field])
                    locked.save()
                    update_fill_state(locked, was_full)
                    return redirect('session_detail', pk=locked.pk)
            else:
                created = form.save(commit=False)
                created.event = event
                created.save()
                return redirect('session_detail', pk=created.pk)
    return render(request, 'events/session_form.html', {'form':form,'event':event,'session':session})

@login_required
def session_detail(request, pk):
    session = get_object_or_404(Session.objects.select_related('event'), pk=pk, deleted=False)
    require_session_access(request.user, session)
    return render(request, 'events/session_detail.html', {'session':session,'registrations':session.registrations.order_by('attendee_name')[:30]})

@login_required
@require_POST
def delete_session(request, pk):
    require_organizer(request.user)
    session = get_object_or_404(Session, pk=pk, deleted=False)
    session.deleted = True
    session.save(update_fields=['deleted'])
    return redirect('event_detail', pk=session.event_id)

@login_required
def assignments(request, pk):
    require_organizer(request.user)
    session = get_object_or_404(Session, pk=pk, deleted=False)
    form = AssignmentForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        SessionAssignment.objects.get_or_create(session=session, user=form.cleaned_data['user'])
        return redirect('assignments', pk=pk)
    return render(request, 'events/assignments.html', {'session':session,'form':form,'assignments':session.assignments.select_related('user')})

@login_required
@require_POST
def unassign(request, pk, assignment_pk):
    require_organizer(request.user)
    get_object_or_404(SessionAssignment, pk=assignment_pk, session_id=pk).delete()
    return redirect('assignments', pk=pk)

@login_required
def my_sessions(request):
    return render(request, 'events/my_sessions.html', {'sessions':visible_sessions(request.user)})
