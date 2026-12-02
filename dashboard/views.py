from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from .queries import dashboard_data
from registrations.services import expire_due

@login_required
def index(request):
    expire_due()
    return render(request,'dashboard/index.html',dashboard_data(request.user))
