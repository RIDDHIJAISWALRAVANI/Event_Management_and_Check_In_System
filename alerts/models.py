from django.db import models

class CapacityAlert(models.Model):
    session = models.ForeignKey('events.Session', on_delete=models.PROTECT, related_name='capacity_alerts')
    cycle = models.PositiveIntegerField()
    dismissed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        constraints = [models.UniqueConstraint(fields=['session','cycle'], name='one_alert_per_fill_cycle')]
