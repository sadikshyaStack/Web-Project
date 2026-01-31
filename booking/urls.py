from django.urls import path
from . import views

urlpatterns = [
    path('appointments/', views.appointments_create, name='appointments'),
    path('appointments/list/', views.appointments, name='appointments_list'),
    path('dashboard/', views.user_dashboard, name='user_dashboard'),
    path('appointments/<int:appointment_id>/cancel/', views.cancel_appointment, name='cancel_appointment'),
]
