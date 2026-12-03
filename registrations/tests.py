from datetime import timedelta
from django.conf import settings
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import DatabaseError, transaction
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from accounts.models import User
from alerts.models import CapacityAlert
from events.models import Event, Session, SessionAssignment
from .models import Registration, TimelineEntry
from .services import change_status, expire_session, reserve

class WorkflowTests(TestCase):
    def setUp(self):
        self.organizer = User.objects.create_user(email='organizer@example.com', password='TestPass123!', role=User.Role.ORGANIZER)
        self.staff = User.objects.create_user(email='staff@example.com', password='TestPass123!', role=User.Role.STAFF)
        self.other = User.objects.create_user(email='other@example.com', password='TestPass123!', role=User.Role.STAFF)
        self.event = Event.objects.create(name='Summit', description='Demo', start_date=timezone.localdate(), end_date=timezone.localdate(), venue='Hall')
        self.session = Session.objects.create(event=self.event, title='Opening', starts_at=timezone.now(), duration_minutes=60, location='Room A', capacity=1)
        SessionAssignment.objects.create(session=self.session, user=self.staff)

    def test_capacity_lifecycle_alerts_and_timeline(self):
        reg = reserve(self.session.pk, 'Ada', 'ADA@example.com', self.staff)
        self.session.refresh_from_db()
        self.assertEqual(self.session.occupied_count, 1)
        self.assertEqual(CapacityAlert.objects.filter(dismissed=False).count(), 1)
        with self.assertRaisesMessage(ValidationError, 'capacity'):
            reserve(self.session.pk, 'Bob', 'bob@example.com', self.organizer)
        change_status(reg.pk, Registration.Status.CONFIRMED, self.staff)
        with self.assertRaises(ValidationError):
            change_status(reg.pk, Registration.Status.EXPIRED, self.organizer)
        change_status(reg.pk, Registration.Status.CANCELLED, self.staff)
        self.session.refresh_from_db()
        self.assertEqual(self.session.occupied_count, 0)
        reserve(self.session.pk, 'Bob', 'bob@example.com', self.organizer)
        self.assertEqual(CapacityAlert.objects.count(), 2)
        self.assertEqual(reg.timeline.count(), 3)
        entry = reg.timeline.first()
        entry.note = 'tamper'
        with self.assertRaises(ValueError): entry.save()
        with self.assertRaises(ValueError): entry.delete()

    def test_database_rejects_direct_timeline_edit_and_delete(self):
        reg = reserve(self.session.pk, 'Ada', 'ada@example.com', self.organizer)
        with self.assertRaises(DatabaseError), transaction.atomic():
            TimelineEntry.objects.filter(registration=reg).update(note='rewritten')
        with self.assertRaises(DatabaseError), transaction.atomic():
            TimelineEntry.objects.filter(registration=reg).delete()
        self.assertEqual(reg.timeline.count(), 1)

    def test_expiry_frees_seat_and_rejects_late_confirmation(self):
        reg = reserve(self.session.pk, 'Ada', 'ada@example.com', self.organizer)
        Registration.objects.filter(pk=reg.pk).update(reserved_at=timezone.now()-timedelta(minutes=settings.RESERVATION_HOLD_MINUTES+1))
        self.assertEqual(expire_session(self.session.pk), 1)
        with self.assertRaises(ValidationError):
            change_status(reg.pk, Registration.Status.CONFIRMED, self.organizer)
        self.session.refresh_from_db()
        self.assertEqual(self.session.occupied_count, 0)

    def test_staff_scope_is_server_enforced(self):
        with self.assertRaises(PermissionDenied):
            reserve(self.session.pk, 'Ada', 'ada@example.com', self.other)
        self.client.force_login(self.staff)
        self.assertEqual(self.client.get(reverse('event_new')).status_code, 403)
        self.assertEqual(self.client.get(reverse('assignments', args=[self.session.pk])).status_code, 403)
        self.assertEqual(self.client.get(reverse('session_detail', args=[self.session.pk])).status_code, 200)
        self.client.force_login(self.other)
        self.assertEqual(self.client.get(reverse('session_detail', args=[self.session.pk])).status_code, 403)

    def test_csv_reports_each_row_and_exports(self):
        self.client.force_login(self.organizer)
        upload = SimpleUploadedFile('people.csv', b'name,email\nAda,ada@example.com\nAda,ada@example.com\nBad,not-an-email\n', content_type='text/csv')
        response = self.client.post(reverse('csv_import', args=[self.session.pk]), {'file':upload})
        self.assertContains(response, 'Created')
        self.assertContains(response, 'Duplicate')
        self.assertContains(response, 'Invalid')
        self.assertEqual(Registration.objects.count(), 1)
        response = self.client.get(reverse('csv_export', args=[self.session.pk]))
        self.assertContains(response, 'ada@example.com')
        self.assertContains(response, 'Reserved')

    def test_dashboard_search_and_pages_render(self):
        reserve(self.session.pk, 'Ada', 'ada@example.com', self.organizer)
        self.client.force_login(self.organizer)
        for name, url in [('dashboard',reverse('dashboard')),('event',reverse('event_detail',args=[self.event.pk])),('registration',reverse('registration_list')+'?q=Ada'),('alert',reverse('alert_list'))]:
            with self.subTest(name=name):
                self.assertEqual(self.client.get(url).status_code, 200)
        response = self.client.get(reverse('registration_list')+'?q=nobody')
        self.assertContains(response, '0 matches')

    def test_dismissed_alert_returns_only_after_free_and_refill(self):
        first = reserve(self.session.pk, 'Ada', 'ada@example.com', self.organizer)
        alert = CapacityAlert.objects.get()
        self.client.force_login(self.organizer)
        self.client.post(reverse('alert_dismiss', args=[alert.pk]))
        self.assertContains(self.client.get(reverse('dashboard')), 'Alerts <span class="badge">0</span>', html=True)
        change_status(first.pk, Registration.Status.CANCELLED, self.organizer)
        self.assertEqual(self.client.get(reverse('alert_list')).context['alerts'].count(), 0)
        reserve(self.session.pk, 'Bob', 'bob@example.com', self.organizer)
        self.assertEqual(self.client.get(reverse('alert_list')).context['alerts'].count(), 1)

    def test_search_is_scoped_and_paginated(self):
        reserve(self.session.pk, 'Ada', 'ada@example.com', self.organizer)
        other_event = Event.objects.create(name='Private', start_date=timezone.localdate(), end_date=timezone.localdate(), venue='Hall')
        other_session = Session.objects.create(event=other_event, title='Private session', starts_at=timezone.now(), duration_minutes=60, location='Room', capacity=1)
        reserve(other_session.pk, 'Private attendee', 'private@example.com', self.organizer)
        self.client.force_login(self.staff)
        response = self.client.get(reverse('registration_list') + '?q=private')
        self.assertContains(response, '0 matches')
        self.assertNotContains(response, 'private@example.com')

    def test_dashboard_keeps_same_named_sessions_separate(self):
        reserve(self.session.pk, 'Ada', 'ada@example.com', self.organizer)
        second = Session.objects.create(event=self.event, title=self.session.title, starts_at=timezone.now(), duration_minutes=60, location='Room B', capacity=2)
        reserve(second.pk, 'Bob', 'bob@example.com', self.organizer)
        self.client.force_login(self.organizer)
        response = self.client.get(reverse('dashboard'))
        rows = response.context['by_session']
        self.assertEqual(len(rows), 2)
        self.assertEqual({row['session_id'] for row in rows}, {self.session.pk, second.pk})
        self.assertContains(response, f'#{self.session.pk}, Room A')
        self.assertContains(response, f'#{second.pk}, Room B')

    def test_checked_in_cannot_cancel_and_history_survives_soft_delete(self):
        reg = reserve(self.session.pk, 'Ada', 'ada@example.com', self.organizer)
        change_status(reg.pk, Registration.Status.CONFIRMED, self.organizer)
        change_status(reg.pk, Registration.Status.CHECKED_IN, self.organizer)
        with self.assertRaises(ValidationError):
            change_status(reg.pk, Registration.Status.CANCELLED, self.organizer)
        self.client.force_login(self.organizer)
        self.client.post(reverse('session_delete', args=[self.session.pk]))
        self.assertEqual(reg.timeline.count(), 3)
