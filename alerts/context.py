from django.db.models import F

def alert_count(request):
    if not request.user.is_authenticated:
        return {'alert_count': 0}
    from accounts.permissions import is_organizer
    from .models import CapacityAlert
    if not is_organizer(request.user):
        return {'alert_count': 0}
    return {'alert_count': CapacityAlert.objects.filter(dismissed=False, session__deleted=False, session__event__archived=False, session__occupied_count=F('session__capacity'), cycle=F('session__fill_cycle')).count()}
