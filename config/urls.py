from django.contrib import admin
from django.urls import include, path
from django.contrib.auth.views import LoginView, LogoutView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('login/', LoginView.as_view(template_name='accounts/login.html'), name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('', include('dashboard.urls')),
    path('events/', include('events.urls')),
    path('registrations/', include('registrations.urls')),
    path('alerts/', include('alerts.urls')),
]
