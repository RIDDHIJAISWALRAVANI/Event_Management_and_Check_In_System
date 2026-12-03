from datetime import timedelta
from django.db.models import Count, F
from django.db.models.functions import TruncDate
from django.utils import timezone
from events.selectors import visible_sessions
from registrations.models import Registration

def dashboard_data(user):
    now = timezone.localtime()
    today = now.date()
    sessions = visible_sessions(user)
    regs = Registration.objects.filter(session__in=sessions)
    since = today - timedelta(days=13)
    daily_rows = regs.filter(status=Registration.Status.CHECKED_IN, status_changed_at__date__gte=since).annotate(day=TruncDate('status_changed_at')).values('day').annotate(total=Count('id'))
    daily = {row['day'].isoformat(): row['total'] for row in daily_rows}
    days = [since + timedelta(days=i) for i in range(14)]
    return {
      'sessions_today':sessions.filter(starts_at__date=today).count(),
      'checked_in_today':regs.filter(status=Registration.Status.CHECKED_IN, status_changed_at__date=today).count(),
      'expired_week':regs.filter(status=Registration.Status.EXPIRED, status_changed_at__gte=timezone.now()-timedelta(days=7)).count(),
      'full_sessions':sessions.filter(occupied_count__gte=F('capacity')).count(),
      'by_status':list(regs.values('status').annotate(total=Count('pk')).order_by('status')),
      'by_session':list(regs.values('session_id','session__title','session__event__name','session__location').annotate(total=Count('pk')).order_by('session__event__name','session__title','session_id')),
      'chart_labels':[d.isoformat() for d in days],
      'chart_values':[daily.get(d.isoformat(),0) for d in days],
    }
