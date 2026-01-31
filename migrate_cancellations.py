#!/usr/bin/env python
import os
import django

# Set up Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'salon_project.settings')
django.setup()

from booking.models import Appointment, Cancellation
from django.utils import timezone

print("=" * 60)
print("MIGRATING EXISTING CANCELLED APPOINTMENTS")
print("=" * 60)

# Find all cancelled appointments that don't have cancellation records
cancelled_appointments = Appointment.objects.filter(status='cancelled')

total_cancelled = cancelled_appointments.count()
migrated = 0
skipped = 0

print(f"Found {total_cancelled} cancelled appointments")

for appointment in cancelled_appointments:
    # Check if cancellation record already exists
    existing = Cancellation.objects.filter(appointment=appointment).exists()
    
    if existing:
        print(f"⏭️  Skipping - Cancellation record already exists for appointment {appointment.id}")
        skipped += 1
        continue
    
    # Create cancellation record
    try:
        # Map the cancelled reason to database reason
        reason_mapping = {
            'Schedule conflict': 'schedule_conflict',
            'Emergency': 'emergency', 
            'Feeling unwell': 'feeling_unwell',
            'Work commitment': 'work_commitment',
            'Personal reasons': 'personal_reasons',
            'Found alternative service': 'found_alternative',
            'Financial reasons': 'financial_reasons',
        }
        
        cancelled_reason = appointment.cancelled_reason or 'Cancelled by customer'
        mapped_reason = reason_mapping.get(cancelled_reason, 'other')
        other_text = cancelled_reason if mapped_reason == 'other' else ''
        
        cancellation_record = Cancellation.objects.create(
            appointment=appointment,
            user=appointment.user,  # Use appointment user
            reason=mapped_reason,
            other_reason_text=other_text,
            cancelled_at=appointment.cancelled_at or timezone.now(),
            ip_address='127.0.0.1',  # Default IP
            user_agent='Migration Script',  # Default user agent
            admin_email_sent=True,  # Assume emails were sent
            user_email_sent=True,
        )
        
        print(f"✅ Migrated appointment {appointment.id} - {appointment.name}")
        migrated += 1
        
    except Exception as e:
        print(f"❌ Error migrating appointment {appointment.id}: {str(e)}")

print("\n" + "=" * 60)
print("MIGRATION COMPLETE")
print("=" * 60)
print(f"Total cancelled appointments: {total_cancelled}")
print(f"Successfully migrated: {migrated}")
print(f"Skipped (already existed): {skipped}")
print(f"Failed: {total_cancelled - migrated - skipped}")

print(f"\n🎯 Total cancellations in database: {Cancellation.objects.count()}")
