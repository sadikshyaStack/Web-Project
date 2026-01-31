from datetime import datetime, timedelta, time
from django.db.models import Q
from .models import AvailableSlot, Appointment, Staff


def is_slot_available(date, time, staff=None):
    """
    Check if a slot is available for booking.
    Considers both pending and confirmed appointments as blocking slots.
    """
    conflicting_appointments = Appointment.objects.filter(
        appointment_date=date,
        appointment_time=time,
        status__in=['pending', 'confirmed']  # Both pending and confirmed block slots
    )
    
    if staff:
        conflicting_appointments = conflicting_appointments.filter(staff=staff)
    
    return conflicting_appointments.count() == 0


def process_appointment_slot(appointment):
    """
    Checks appointment conflicts, confirms slot if available,
    updates appointment status, and sends email.
    Works without requiring pre-existing AvailableSlot objects.
    """
    from django.conf import settings
    from django.core.mail import send_mail
    
    # ---------------------------
    # CALCULATE SERVICE DURATION
    # ---------------------------
    total_duration = 60  # Default 60 minutes
    if appointment.services.exists():
        durations = appointment.services.values_list('duration_minutes', flat=True)
        durations = [d for d in durations if d is not None and d > 0]
        if durations:
            total_duration = sum(durations)
        else:
            total_duration = 60  # Default if no duration specified

    # ---------------------------
    # APPOINTMENT TIME RANGE
    # ---------------------------
    appointment_datetime = datetime.combine(
        appointment.appointment_date,
        appointment.appointment_time
    )
    appointment_end = appointment_datetime + timedelta(minutes=total_duration)
    appointment_end_time = appointment_end.time()

    # ---------------------------
    # FIND AVAILABLE STAFF
    # ---------------------------
    available_staff = Staff.objects.filter(
        is_active=True,
        is_available=True
    )

    if not available_staff.exists():
        appointment.status = 'cancelled'
        appointment.cancelled_reason = "No staff available"
        appointment.cancelled_at = datetime.now()
        appointment.save()
        return False

    # ---------------------------
    # CHECK STAFF WORKING HOURS AND CONFLICTS
    # ---------------------------
    selected_staff = None
    
    for staff in available_staff:
        # Check if within working hours
        if not (staff.working_hours_start <= appointment.appointment_time <= staff.working_hours_end):
            continue
            
        # Check for conflicts with existing confirmed appointments
        conflicting_appointments = Appointment.objects.filter(
            staff=staff,
            appointment_date=appointment.appointment_date,
            status='confirmed'
        )
        
        has_conflict = False
        for existing in conflicting_appointments:
            existing_start = datetime.combine(
                existing.appointment_date,
                existing.appointment_time
            )
            
            # Get existing appointment duration
            existing_durations = existing.services.values_list('duration_minutes', flat=True)
            existing_durations = [d for d in existing_durations if d is not None and d > 0]
            existing_duration = sum(existing_durations) if existing_durations else 60
            existing_end = existing_start + timedelta(minutes=existing_duration)
            
            # Check if times overlap
            if not (appointment_end <= existing_start or appointment_datetime >= existing_end):
                has_conflict = True
                break

        if not has_conflict:
            selected_staff = staff
            break

    # ---------------------------
    # IF NO STAFF FOUND, CANCEL APPOINTMENT
    # ---------------------------
    if not selected_staff:
        appointment.status = 'cancelled'
        appointment.cancelled_reason = "No staff available for selected time"
        appointment.cancelled_at = datetime.now()
        appointment.save()
        return False

    # ---------------------------
    # CONFIRM APPOINTMENT ✅
    # ---------------------------
    appointment.status = 'confirmed'
    appointment.staff = selected_staff
    appointment.save()

    try:
        send_mail(
            subject="Appointment Confirmed – Glamour Touch",
            message=(
                f"Dear {appointment.name},\n\n"
                f"Your appointment has been CONFIRMED successfully.\n\n"
                f"📅 Date: {appointment.appointment_date}\n"
                f"⏰ Time: {appointment.appointment_time}\n\n"
                f"Please arrive at the salon at least 10 minutes before "
                f"your scheduled time.\n\n"
                f"Thank you for choosing Glamour Touch.\n"
                f"We look forward to serving you!"
            ),
            from_email=getattr(settings, 'DEFAULT_FROM_EMAIL', 'noreply@glamourtouchnepal.com'),
            recipient_list=[appointment.email],
            fail_silently=True,
        )
    except Exception:
        pass  # Email sending failed, but appointment is still confirmed

    return True
