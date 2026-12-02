from django.urls import path
from . import views
urlpatterns = [path('',views.alert_list,name='alert_list'),path('<int:pk>/dismiss/',views.dismiss,name='alert_dismiss')]
