from datetime import timedelta
from django.conf import settings
from django.core.management.base import BaseCommand
from django.utils import timezone
from registrations.models import Registration
from registrations.services import expire_session

class Command(BaseCommand):
    help = 'Expire reservations older than the configured holding window.'
    def handle(self, *args, **options):
        cutoff = timezone.now() - timedelta(minutes=settings.RESERVATION_HOLD_MINUTES)
        ids = Registration.objects.filter(status=Registration.Status.RESERVED, reserved_at__lt=cutoff).values_list('session_id', flat=True).distinct()
        total = sum(expire_session(pk) for pk in list(ids))
        self.stdout.write(f'Expired {total} reservations')
