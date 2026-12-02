import os
from datetime import timedelta
from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone
from accounts.models import User
from events.models import Event, Session, SessionAssignment
from registrations.models import Registration
from registrations.services import change_status, reserve

class Command(BaseCommand):
    help = 'Create a repeatable sample event and two demo accounts. Passwords come from environment variables.'
    def handle(self, *args, **options):
        organizer_password = os.getenv('DEMO_ORGANIZER_PASSWORD')
        staff_password = os.getenv('DEMO_STAFF_PASSWORD')
        if not organizer_password or not staff_password:
            raise CommandError('Set DEMO_ORGANIZER_PASSWORD and DEMO_STAFF_PASSWORD first.')
        organizer, _ = User.objects.get_or_create(email='organizer@demo.example', defaults={'role':User.Role.ORGANIZER})
        staff, _ = User.objects.get_or_create(email='staff@demo.example', defaults={'role':User.Role.STAFF})
        organizer.role = User.Role.ORGANIZER
        staff.role = User.Role.STAFF
        organizer.set_password(organizer_password)
        staff.set_password(staff_password)
        organizer.save()
        staff.save()
        today = timezone.localdate()
        event, _ = Event.objects.get_or_create(name='Demo Conference', defaults={'description':'A sample two-day event','start_date':today,'end_date':today+timedelta(days=1),'venue':'City Convention Centre'})
        sessions = []
        for title, hours, cap in [('Opening keynote',2,3),('Workshop: safer systems',5,5),('Evening panel',9,4)]:
            session, _ = Session.objects.get_or_create(event=event, title=title, defaults={'starts_at':timezone.now()+timedelta(hours=hours),'duration_minutes':60,'location':'Main hall' if cap==3 else 'Room B','capacity':cap})
            SessionAssignment.objects.get_or_create(session=session, user=staff)
            sessions.append(session)
        for i, (name, email) in enumerate([('Asha Singh','asha@demo.example'),('Ishan Rao','ishan@demo.example'),('Maya Jain','maya@demo.example')]):
            if not Registration.objects.filter(session=sessions[0], attendee_email=email).exists():
                reg = reserve(sessions[0].pk, name, email, organizer)
                if i == 0:
                    change_status(reg.pk, Registration.Status.CONFIRMED, organizer)
                    change_status(reg.pk, Registration.Status.CHECKED_IN, staff)
                elif i == 1:
                    change_status(reg.pk, Registration.Status.CONFIRMED, organizer)
        if not Registration.objects.filter(session=sessions[1], attendee_email='neha@demo.example').exists():
            reg = reserve(sessions[1].pk, 'Neha Gupta', 'neha@demo.example', staff)
            change_status(reg.pk, Registration.Status.CANCELLED, organizer)
        self.stdout.write(self.style.SUCCESS('Seeded demo accounts, sessions, registrations, and a full-session alert.'))
