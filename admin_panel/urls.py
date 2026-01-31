from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from .views import admin_dashboard, admin_inventory,admin_appointments,admin_availableslots,admin_services,admin_staffs,add_staff,edit_staff,delete_staff,admin_customers,admin_billing,admin_settings,admin_cancellations
urlpatterns = [
    # Default admin site
    path('dashboard/', admin_dashboard, name='adminpanel-dashboard'),
    path('inventory/', admin_inventory, name='adminpanel-inventory'),
    path('appointments/', admin_appointments, name='adminpanel-appointments'),
    path('available slots/', admin_availableslots, name='adminpanel-availableslots'),
    path('services/', admin_services, name='adminpanel-services'),
    path('staffs/', admin_staffs, name='adminpanel-staffs'),  
    path('staffs/add/',add_staff, name='add-staff'),
    path('staffs/edit/<int:staff_id>/',edit_staff, name='edit-staff'),
    path('staffs/delete/<int:staff_id>/',delete_staff, name='delete-staff'),
    path('customers/', admin_customers, name='adminpanel-customers'),
    path('billing/', admin_billing, name='adminpanel-billing'),
    path('settings/', admin_settings, name='adminpanel-settings'),
    path('cancellations/', admin_cancellations, name='adminpanel-cancellations'),

]