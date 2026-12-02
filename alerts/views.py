from django.contrib.auth.decorators import login_required
from django.db.models import F
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from accounts.permissions import require_organizer
from .models import CapacityAlert

@login_required
def alert_list(request):
    require_organizer(request.user)
    alerts = CapacityAlert.objects.filter(dismissed=False, session__deleted=False, session__event__archived=False, session__occupied_count=F('session__capacity'), cycle=F('session__fill_cycle')).select_related('session','session__event')
    return render(request,'alerts/list.html',{'alerts':alerts})

@login_required
@require_POST
def dismiss(request, pk):
    require_organizer(request.user)
    alert = get_object_or_404(CapacityAlert, pk=pk)
    alert.dismissed = True
    alert.save(update_fields=['dismissed'])
    return redirect('alert_list')
