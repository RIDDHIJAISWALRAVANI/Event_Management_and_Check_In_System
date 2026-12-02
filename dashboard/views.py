from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from .queries import dashboard_data

@login_required
def index(request):
    return render(request,'dashboard/index.html',dashboard_data(request.user))
