from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from django.db.models import F, Q

class Event(models.Model):
    name = models.CharField(max_length=180)
    description = models.TextField(blank=True)
    start_date = models.DateField()
    end_date = models.DateField()
    venue = models.CharField(max_length=200)
    archived = models.BooleanField(default=False)
    def __str__(self):
        return self.name
    def clean(self):
        from django.core.exceptions import ValidationError
        if self.start_date and self.end_date and self.end_date < self.start_date:
            raise ValidationError('End date must be on or after start date.')

class Session(models.Model):
    event = models.ForeignKey(Event, on_delete=models.PROTECT, related_name='sessions')
    title = models.CharField(max_length=180)
    starts_at = models.DateTimeField()
    duration_minutes = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    location = models.CharField(max_length=180)
    capacity = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    occupied_count = models.PositiveIntegerField(default=0)
    deleted = models.BooleanField(default=False)
    fill_cycle = models.PositiveIntegerField(default=0)
    class Meta:
        constraints = [models.CheckConstraint(condition=Q(occupied_count__lte=F('capacity')), name='occupied_within_capacity'), models.CheckConstraint(condition=Q(capacity__gte=1), name='positive_capacity')]
    def __str__(self):
        return f'{self.event.name}: {self.title}'

class SessionAssignment(models.Model):
    session = models.ForeignKey(Session, on_delete=models.CASCADE, related_name='assignments')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='assignments')
    class Meta:
        constraints = [models.UniqueConstraint(fields=['session','user'], name='one_assignment_per_staff_session')]
