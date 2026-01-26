from datetime import datetime, timedelta, time
from django.core.mail import send_mail
from django.conf import settings
from django.db.models import Q

from .models import AvailableSlot, Appointment, Staff


def process_appointment_slot(appointment):
    """
    Checks appointment conflicts, confirms slot if available,
    updates appointment status, and sends email.
    Works without requiring pre-existing AvailableSlot objects.
    """

    # ---------------------------
    # CALCULATE SERVICE DURATION
    # ---------------------------
    # Get total duration from selected service types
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
        # Check if appointment time is within staff working hours
        if (staff.working_hours_start <= appointment.appointment_time < staff.working_hours_end):
            # Check if appointment end time is within working hours
            if appointment_end_time <= staff.working_hours_end:
                # Check for existing appointments that conflict
                conflicting_appointments = Appointment.objects.filter(
                    staff=staff,
                    appointment_date=appointment.appointment_date,
                    status__in=['pending', 'confirmed'],
                ).exclude(id=appointment.id)

                # Check for time overlap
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
    # IF NO STAFF FOUND, CHECK FOR PRE-EXISTING SLOTS (FALLBACK)
    # ---------------------------
    if not selected_staff:
        slot = AvailableSlot.objects.filter(
            date=appointment.appointment_date,
            start_time__lte=appointment.appointment_time,
            end_time__gte=appointment_end_time,
            is_available=True
        ).first()

        if slot and slot.staff:
            selected_staff = slot.staff
            # Mark slot as unavailable
            slot.is_available = False
            slot.save()

    # ---------------------------
    # IF STILL NO STAFF AVAILABLE
    # ---------------------------
    if not selected_staff:
        appointment.status = 'cancelled'
        appointment.cancelled_reason = "No staff available for selected time"
        appointment.cancelled_at = datetime.now()
        appointment.save()

        try:
            send_mail(
                subject="Appointment Not Available – Glamour Touch",
                message=(
                    f"Dear {appointment.name},\n\n"
                    f"Unfortunately, we do not have staff availability "
                    f"for your selected time.\n\n"
                    f"📅 Date: {appointment.appointment_date}\n"
                    f"⏰ Time: {appointment.appointment_time}\n\n"
                    f"Please book another appointment at a different time.\n\n"
                    f"Glamour Touch"
                ),
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[appointment.email],
                fail_silently=True,  # Don't fail if email can't be sent
            )
        except Exception:
            pass  # Email sending failed, but continue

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
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[appointment.email],
            fail_silently=True,  # Don't fail if email can't be sent
        )
    except Exception:
        pass  # Email sending failed, but appointment is still confirmed

    return True
