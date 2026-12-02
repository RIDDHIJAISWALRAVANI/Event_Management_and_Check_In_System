from django.urls import path
from . import views
urlpatterns = [
 path('',views.event_list,name='event_list'), path('new/',views.event_form,name='event_new'),
 path('mine/',views.my_sessions,name='my_sessions'),
 path('<int:pk>/',views.event_detail,name='event_detail'), path('<int:pk>/edit/',views.event_form,name='event_edit'),
 path('<int:pk>/archive/',views.archive_event,name='event_archive'),
 path('<int:event_pk>/sessions/new/',views.session_form,name='session_new'),
 path('<int:event_pk>/sessions/<int:pk>/edit/',views.session_form,name='session_edit'),
 path('sessions/<int:pk>/',views.session_detail,name='session_detail'),
 path('sessions/<int:pk>/delete/',views.delete_session,name='session_delete'),
 path('sessions/<int:pk>/assignments/',views.assignments,name='assignments'),
 path('sessions/<int:pk>/assignments/<int:assignment_pk>/remove/',views.unassign,name='unassign'),
]
