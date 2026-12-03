from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from django.db import close_old_connections, connection
from django.core.exceptions import ValidationError
from django.test import TransactionTestCase
from django.utils import timezone
from accounts.models import User
from events.models import Event, Session
from registrations.models import Registration
from registrations.services import reserve

class LastSeatTests(TransactionTestCase):
    def test_two_requests_for_one_seat(self):
        if connection.vendor != 'postgresql':
            self.skipTest('PostgreSQL row locking is required for this concurrency test.')
        organizer = User.objects.create_user(email='o@example.com',password='Password123!',role=User.Role.ORGANIZER)
        event = Event.objects.create(name='Event',start_date=timezone.localdate(),end_date=timezone.localdate(),venue='Venue')
        session = Session.objects.create(event=event,title='One seat',starts_at=timezone.now(),duration_minutes=60,location='Room',capacity=1)
        barrier = Barrier(2)
        def attempt(index):
            close_old_connections()
            barrier.wait()
            try:
                reserve(session.pk,f'Person {index}',f'{index}@example.com',organizer)
                return True
            except ValidationError:
                return False
            finally:
                # The executor threads outlive their queries; Django's test runner
                # cannot drop the PostgreSQL test database while these stay open.
                connection.close()
        with ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(attempt,[1,2]))
        self.assertEqual(sorted(results),[False,True])
        self.assertEqual(Registration.objects.filter(session=session).count(),1)
