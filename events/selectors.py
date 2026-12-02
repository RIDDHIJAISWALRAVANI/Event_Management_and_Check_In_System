from accounts.permissions import is_organizer
from .models import Session

def visible_sessions(user, include_archived=False):
    qs = Session.objects.select_related('event').filter(deleted=False)
    if not include_archived:
        qs = qs.filter(event__archived=False)
    if not is_organizer(user):
        qs = qs.filter(assignments__user=user)
    return qs.distinct()
