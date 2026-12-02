from django.db.models import Q
from events.selectors import visible_sessions
from .models import Registration

SORTS = {'reserved':('-reserved_at','-pk'), 'status':('status','-reserved_at'), 'session':('session__title','-reserved_at')}
def filtered_registrations(user, params):
    qs = Registration.objects.filter(session__in=visible_sessions(user)).select_related('session','session__event')
    if params.get('q'):
        qs = qs.filter(Q(attendee_name__icontains=params['q']) | Q(attendee_email__icontains=params['q']))
    if params.get('event'):
        qs = qs.filter(session__event_id=params['event'])
    if params.get('session'):
        qs = qs.filter(session_id=params['session'])
    if params.get('status'):
        qs = qs.filter(status=params['status'])
    return qs.order_by(*SORTS.get(params.get('sort'), SORTS['reserved']))
