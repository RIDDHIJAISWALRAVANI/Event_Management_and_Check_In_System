from django.core.management.base import BaseCommand
from registrations.services import expire_due

class Command(BaseCommand):
    help = 'Expire reservations older than the configured holding window.'
    def handle(self, *args, **options):
        self.stdout.write(f'Expired {expire_due()} reservations')
