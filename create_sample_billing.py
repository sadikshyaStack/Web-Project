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
print("CREATING SAMPLE BILLING DATA")
print("=" * 60)

# Get services and staff
services = list(Service.objects.filter(is_active=True))
staff_list = list(Staff.objects.filter(is_active=True))

if not services:
    print("No services found! Creating sample services first...")
    # Create sample services
    sample_services = [
        {"name": "Haircut", "description": "Professional haircut", "price": 500},
        {"name": "Hair Coloring", "description": "Full hair coloring", "price": 1200},
        {"name": "Facial", "description": "Deep cleansing facial", "price": 800},
        {"name": "Manicure", "description": "Classic manicure", "price": 400},
        {"name": "Pedicure", "description": "Spa pedicure", "price": 600},
    ]
    
    for service_data in sample_services:
        service = Service.objects.create(
            name=service_data["name"],
            description=service_data["description"],
            price=service_data["price"],
            is_active=True
        )
        services.append(service)
        print(f"Created service: {service.name}")

if not staff_list:
    print("No staff found! Creating sample staff...")
    # Create sample staff
    from booking.models import User
    staff_user = User.objects.create_user(
        email='staff@glamourtouchnepal.com',
        first_name='Sarah',
        last_name='Johnson',
        password='staff123',
        role='staff'
    )
    staff = Staff.objects.create(
        user=staff_user,
        phone='9876543210',
        position='Senior Stylist',
        is_active=True
    )
    staff_list.append(staff)
    print(f"Created staff: {staff_user.get_full_name()}")

# Create sample completed appointments for billing
sample_customers = [
    {"name": "Rita Sharma", "email": "rita@email.com", "phone": "9845123456"},
    {"name": "Sita Thapa", "email": "sita@email.com", "phone": "9856123456"},
    {"name": "Maya Gurung", "email": "maya@email.com", "phone": "9867123456"},
    {"name": "Anita Magar", "email": "anita@email.com", "phone": "9878123456"},
    {"name": "Pooja Karki", "email": "pooja@email.com", "phone": "9889123456"},
    {"name": "Laxmi Rai", "email": "laxmi@email.com", "phone": "9890123456"},
    {"name": "Gita Lama", "email": "gita@email.com", "phone": "9812345678"},
    {"name": "Sushma Tamang", "email": "sushma@email.com", "phone": "9823456789"},
]

created_count = 0

for i, customer in enumerate(sample_customers):
    # Create appointment for different dates
    days_ago = random.randint(0, 30)
    appointment_date = timezone.now().date() - timedelta(days=days_ago)
    
    # Random time
    appointment_time = datetime.strptime(f"{random.randint(9, 18):02d}:{random.choice([0, 15, 30, 45]):02d}", "%H:%M").time()
    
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
        created_at=appointment_date - timedelta(days=random.randint(1, 7))
    )
    
    # Add 1-3 services to each appointment
    selected_services = random.sample(services, random.randint(1, min(3, len(services))))
    appointment.services.set(selected_services)
    
    # Calculate total
    total = sum(service.price for service in selected_services)
    created_count += 1
    
    print(f"Created appointment {created_count}: {customer['name']} - Total: Rs.{total}")

print("\n" + "=" * 60)
print("SAMPLE BILLING DATA CREATED")
print("=" * 60)
print(f"Created {created_count} sample completed appointments")
print(f"Total services: {Service.objects.count()}")
print(f"Total staff: {Staff.objects.count()}")

# Calculate totals
completed_appointments = Appointment.objects.filter(status='completed')
total_revenue = 0
for apt in completed_appointments:
    total_revenue += sum(service.price for service in apt.services.all())

print(f"Total completed appointments: {completed_appointments.count()}")
print(f"Total revenue: Rs.{total_revenue}")

print(f"\nNow you can visit: http://127.0.0.1:8000/adminpanel/billing/")
print("Login with: admin / admin123")
