from django.conf import settings
from django.db import models

class Registration(models.Model):
    class Status(models.TextChoices):
        RESERVED = 'reserved', 'Reserved'
        CONFIRMED = 'confirmed', 'Confirmed'
        CHECKED_IN = 'checked_in', 'Checked In'
        CANCELLED = 'cancelled', 'Cancelled'
        EXPIRED = 'expired', 'Expired'
    session = models.ForeignKey('events.Session', on_delete=models.PROTECT, related_name='registrations')
    attendee_name = models.CharField(max_length=180)
    attendee_email = models.EmailField()
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.RESERVED)
    reserved_at = models.DateTimeField(auto_now_add=True)
    status_changed_at = models.DateTimeField(auto_now=True)
    class Meta:
        constraints = [models.UniqueConstraint(fields=['session', 'attendee_email'], name='unique_email_per_session')]
        ordering = ['-reserved_at', '-pk']

class TimelineEntry(models.Model):
    class Kind(models.TextChoices):
        CREATED = 'created', 'Created'
        STATUS = 'status', 'Status changed'
        NOTE = 'note', 'Note'
    registration = models.ForeignKey(Registration, on_delete=models.PROTECT, related_name='timeline')
    kind = models.CharField(max_length=10, choices=Kind.choices)
    old_status = models.CharField(max_length=16, blank=True)
    new_status = models.CharField(max_length=16, blank=True)
    note = models.TextField(blank=True)
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.PROTECT)
    occurred_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        ordering = ['occurred_at', 'pk']
    def save(self, *args, **kwargs):
        if self.pk:
            raise ValueError('Timeline entries cannot be edited.')
        return super().save(*args, **kwargs)
    def delete(self, *args, **kwargs):
        raise ValueError('Timeline entries cannot be deleted.')
