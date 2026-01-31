#!/usr/bin/env python
import os
import django

# Set up Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'salon_project.settings')
django.setup()

from booking.models import Appointment, ServiceType, Service, Staff
from django.utils import timezone
from datetime import datetime, timedelta
import random

print("=" * 60)
print("CREATING REALISTIC BILLING DATA")
print("=" * 60)

# Clear existing completed appointments first
Appointment.objects.filter(status='completed').delete()
print("Cleared existing completed appointments")

# Get service types
service_types = list(ServiceType.objects.all())

# Create realistic service types if needed
if len(service_types) < 5:
    # Create realistic salon service types
    realistic_services = [
        {"name": "Basic Haircut", "price": 500, "duration": 30},
        {"name": "Hair Wash & Blow Dry", "price": 400, "duration": 25},
        {"name": "Simple Facial", "price": 600, "duration": 45},
        {"name": "Manicure", "price": 350, "duration": 30},
        {"name": "Pedicure", "price": 450, "duration": 40},
        {"name": "Hair Trim", "price": 300, "duration": 20},
        {"name": "Basic Makeup", "price": 800, "duration": 60},
        {"name": "Hair Styling", "price": 700, "duration": 45},
    ]
    
    for service_data in realistic_services:
        service_type = ServiceType.objects.create(
            name=service_data["name"],
            description=f"Professional {service_data['name'].lower()}",
            price=service_data["price"],
            duration_minutes=service_data["duration"]
        )
        service_types.append(service_type)
        print(f"Created service type: {service_type.name} - Rs.{service_type.price}")

# Get staff
staff_list = list(Staff.objects.filter(is_active=True))

# Create realistic completed appointments
realistic_customers = [
    {"name": "Aisha Karki", "email": "aisha@email.com", "phone": "9845123456"},
    {"name": "Rina Shrestha", "email": "rina@email.com", "phone": "9856123456"},
    {"name": "Sunita Magar", "email": "sunita@email.com", "phone": "9867123456"},
    {"name": "Pramila Gurung", "email": "pramila@email.com", "phone": "9878123456"},
    {"name": "Meera Tamang", "email": "meera@email.com", "phone": "9889123456"},
    {"name": "Laxmi Rai", "email": "laxmi@email.com", "phone": "9890123456"},
    {"name": "Gita Lama", "email": "gita@email.com", "phone": "9812345678"},
    {"name": "Sushma Thapa", "email": "sushma@email.com", "phone": "9823456789"},
    {"name": "Anita Sharma", "email": "anita@email.com", "phone": "9834567890"},
    {"name": "Maya Bista", "email": "maya@email.com", "phone": "9845678901"},
]

created_count = 0
today_count = 0
today_revenue = 0

for i, customer in enumerate(realistic_customers):
    # Mix of dates - some today, some recent
    if i < 3:  # First 3 are today's appointments
        appointment_date = timezone.now().date()
        today_count += 1
    else:
        days_ago = random.randint(1, 15)
        appointment_date = timezone.now().date() - timedelta(days=days_ago)
    
    # Random time during business hours
    appointment_time = datetime.strptime(f"{random.randint(9, 17):02d}:{random.choice([0, 15, 30, 45]):02d}", "%H:%M").time()
    
    # Create appointment
    appointment = Appointment.objects.create(
        name=customer["name"],
        email=customer["email"],
        phone=customer["phone"],
        appointment_date=appointment_date,
        appointment_time=appointment_time,
        status="completed",
        staff=random.choice(staff_list) if staff_list else None,
        cancelled_at=None,
        cancelled_reason="",
        created_at=appointment_date - timedelta(days=random.randint(1, 3))
    )
    
    # Add 1-2 services (more realistic)
    num_services = random.randint(1, 2)
    selected_service_types = random.sample(service_types, num_services)
    appointment.services.set(selected_service_types)
    
    # Calculate total
    total = sum(service_type.price for service_type in selected_service_types)
    created_count += 1
    
    if appointment_date == timezone.now().date():
        today_revenue += total
    
    print(f"Created appointment {created_count}: {customer['name']} - Rs.{total} ({'Today' if appointment_date == timezone.now().date() else appointment_date})")

print("\n" + "=" * 60)
print("REALISTIC BILLING DATA CREATED")
print("=" * 60)
print(f"Created {created_count} completed appointments")
print(f"Today's appointments: {today_count}")
print(f"Today's revenue: Rs.{today_revenue}")

# Calculate totals
completed_appointments = Appointment.objects.filter(status='completed')
total_revenue = sum(sum(service_type.price for service_type in apt.services.all()) for apt in completed_appointments)

print(f"Total completed appointments: {completed_appointments.count()}")
print(f"Total revenue: Rs.{total_revenue}")

# Calculate month revenue
from datetime import date
month_start = date.today().replace(day=1)
month_appointments = completed_appointments.filter(appointment_date__gte=month_start)
month_revenue = sum(sum(service_type.price for service_type in apt.services.all()) for apt in month_appointments)

print(f"This month's revenue: Rs.{month_revenue}")

print(f"\nPerfect for screenshots!")
print("Visit: http://127.0.0.1:8000/adminpanel/billing/")
print("Login with: admin / admin123")
