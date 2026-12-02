from django.urls import path
from . import views
urlpatterns = [
 path('',views.registration_list,name='registration_list'),
 path('session/<int:session_pk>/new/',views.registration_new,name='registration_new'),
 path('session/<int:session_pk>/import/',views.csv_import,name='csv_import'),
 path('session/<int:session_pk>/export/',views.csv_export,name='csv_export'),
 path('<int:pk>/',views.registration_detail,name='registration_detail'),
 path('<int:pk>/status/',views.registration_transition,name='registration_transition'),
 path('<int:pk>/note/',views.registration_note,name='registration_note'),
]
