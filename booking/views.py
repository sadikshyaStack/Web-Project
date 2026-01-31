from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required
from django.views.decorators.http import require_POST
from django.http import JsonResponse
from django.contrib import messages
from django.utils import timezone
from django.core.mail import send_mail
from django.conf import settings
from django.contrib import messages
from .models import Service, Staff, Appointment, Contact





# 🔹 CONTACT FORM SUBMISSION
def contact_submit(request):
    """
    Handle contact form submission
    """
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        email = request.POST.get('email', '').strip()
        subject = request.POST.get('subject', '').strip()
        message = request.POST.get('message', '').strip()
        
        # Basic validation
        if not all([name, email, subject, message]):
            messages.error(request, 'All fields are required.')
            return redirect('contact')
        
        # Create contact record
        try:
            Contact.objects.create(
                name=name,
                email=email,
                subject=subject,
                message=message
            )
            messages.success(request, 'Your message has been sent successfully! We\'ll get back to you soon.')
        except Exception as e:
            messages.error(request, 'Sorry, there was an error sending your message. Please try again.')
        
        return redirect('contact')
    
    return redirect('contact')


# 🔹 PUBLIC: Appointment booking page

def appointments_create(request):

    if request.method == "POST":

        Appointment.objects.create(

            name=request.POST.get('name'),

            email=request.POST.get('email'),

            phone=request.POST.get('phone'),

            service=request.POST.get('service'),



            haircut_type=request.POST.get('haircutType'),

            makeup_type=request.POST.get('makeupType'),

            manicure_type=request.POST.get('manicureType'),

            pedicure_type=request.POST.get('pedicureType'),

            skincare_type=request.POST.get('skincareType'),

            nailextension_type=request.POST.get('nailextensionType'),



            appointment_date=request.POST.get('date'),

            appointment_time=request.POST.get('time'),



            notes=request.POST.get('notes'),

            

        )

        return redirect('appointments')



    return render(request, 'appointments.html')







# 🔹 PUBLIC: Appointment list page

def appointments(request):

    all_appointments = Appointment.objects.all()

    return render(request, "appointments_list.html", {

        "appointments": all_appointments

    })





# 🔹 CANCEL APPOINTMENT (AJAX)
@login_required
@require_POST
def cancel_appointment(request, appointment_id):
    """
    Cancel an appointment - only the owner can cancel
    Returns JSON response for AJAX requests
    """
    try:
        import json
        
        # Get the appointment
        appointment = get_object_or_404(Appointment, id=appointment_id)
        
        # Security check: only the owner can cancel
        if appointment.user != request.user:
            return JsonResponse({
                'success': False,
                'message': 'You are not authorized to cancel this appointment.'
            }, status=403)
        
        # Check if appointment can be cancelled (pending and confirmed appointments)
        if appointment.status not in ['pending', 'confirmed']:
            return JsonResponse({
                'success': False,
                'message': 'This appointment cannot be cancelled.'
            }, status=400)
        
        # Get cancellation reason from request
        try:
            data = json.loads(request.body)
            cancellation_reason = data.get('reason', 'Cancelled by customer')
        except:
            cancellation_reason = 'Cancelled by customer'
        
        # Update appointment
        appointment.status = 'cancelled'
        appointment.cancelled_at = timezone.now()
        appointment.cancelled_reason = cancellation_reason
        appointment.save()
        
        # Create cancellation record
        from booking.models import Cancellation
        
        # Map the frontend reason to database reason
        reason_mapping = {
            'Schedule conflict': 'schedule_conflict',
            'Emergency': 'emergency', 
            'Feeling unwell': 'feeling_unwell',
            'Work commitment': 'work_commitment',
            'Personal reasons': 'personal_reasons',
            'Found alternative service': 'found_alternative',
            'Financial reasons': 'financial_reasons',
            'Other': 'other'
        }
        
        mapped_reason = reason_mapping.get(cancellation_reason, 'other')
        other_text = cancellation_reason if mapped_reason == 'other' else ''
        
        cancellation_record = Cancellation.objects.create(
            appointment=appointment,
            user=request.user,
            reason=mapped_reason,
            other_reason_text=other_text,
            ip_address=request.META.get('REMOTE_ADDR'),
            user_agent=request.META.get('HTTP_USER_AGENT', '')[:500],  # Limit length
            admin_email_sent=False,  # Will update after sending
            user_email_sent=False,   # Will update after sending
        )
        
        # Send email notification to admin with detailed reason
        admin_email_sent = False
        try:
            send_mail(
                subject=f"🚨 APPOINTMENT CANCELLED - {appointment.name}",
                message=(
                    f"Dear Admin,\n\n"
                    f"URGENT: An appointment has been cancelled by the customer.\n\n"
                    f"🚨 CANCELLATION DETAILS 🚨\n\n"
                    f"Customer Information:\n"
                    f"Name: {appointment.name}\n"
                    f"Email: {appointment.email}\n"
                    f"Phone: {appointment.phone}\n"
                    f"User Account: {appointment.user.email if appointment.user else 'Guest'}\n\n"
                    f"Cancelled Appointment Details:\n"
                    f"Date: {appointment.appointment_date}\n"
                    f"Time: {appointment.appointment_time}\n"
                    f"Cancelled at: {appointment.cancelled_at.strftime('%Y-%m-%d %H:%M:%S')}\n"
                    f"Reason: {cancellation_reason}\n\n"
                    f"Staff: {appointment.staff.user.get_full_name if appointment.staff else 'Not assigned'}\n"
                    f"Services: {', '.join([service.name for service in appointment.services.all()])}\n\n"
                    f"⚡ ACTION REQUIRED ⚡\n"
                    f"• The time slot is now available for other bookings\n"
                    f"• Update your schedule if needed\n"
                    f"• Contact customer if follow-up is required\n"
                    f"• Consider reaching out if reason seems concerning\n\n"
                    f"Regards,\n"
                    f"Glamour Touch System"
                ),
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[settings.ADMIN_EMAIL],  # Send to admin
                fail_silently=True,
            )
            admin_email_sent = True
        except Exception as e:
            # Log error but don't fail the cancellation
            print(f"Failed to send admin notification email: {e}")
        
        # Send confirmation email to user
        user_email_sent = False
        try:
            send_mail(
                subject="Appointment Cancelled - Glamour Touch",
                message=(
                    f"Dear {appointment.name},\n\n"
                    f"Your appointment has been successfully cancelled.\n\n"
                    f"📋 Cancelled Appointment Details:\n"
                    f"Date: {appointment.appointment_date}\n"
                    f"Time: {appointment.appointment_time}\n"
                    f"Cancelled at: {appointment.cancelled_at.strftime('%Y-%m-%d %H:%M:%S')}\n"
                    f"Reason: {cancellation_reason}\n\n"
                    f"Services: {', '.join([service.name for service in appointment.services.all()])}\n\n"
                    f"💡 What's Next:\n"
                    f"• The time slot is now available for other customers\n"
                    f"• You can book a new appointment anytime\n"
                    f"• We hope to see you again soon!\n\n"
                    f"📅 To Book a New Appointment:\n"
                    f"Visit: http://127.0.0.1:8000/appointments/\n\n"
                    f"📊 Your Dashboard:\n"
                    f"View all your appointments: http://127.0.0.1:8000/dashboard/\n\n"
                    f"Thank you for your understanding!\n\n"
                    f"Best regards,\n"
                    f"Glamour Touch Team\n"
                    f"📞 +977-98xxxxxxxx\n"
                    f"📍 Pokhara-7, Nepal"
                ),
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[appointment.email],
                fail_silently=True,
            )
            user_email_sent = True
        except Exception as e:
            # Log error but don't fail the cancellation
            print(f"Failed to send user confirmation email: {e}")
        
        # Update cancellation record with email status
        cancellation_record.admin_email_sent = admin_email_sent
        cancellation_record.user_email_sent = user_email_sent
        cancellation_record.save()
        
        return JsonResponse({
            'success': True,
            'message': 'Appointment cancelled successfully.'
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': 'An error occurred while cancelling the appointment.'
        }, status=500)


# 🔹 USER DASHBOARD
@login_required
def user_dashboard(request):
    """
    Show user's appointments and statistics
    """
    user = request.user
    
    # Get user's appointments
    user_appointments = Appointment.objects.filter(user=user).order_by('-appointment_date', '-appointment_time')
    
    # Calculate statistics
    upcoming_appointments = user_appointments.filter(
        appointment_date__gte=timezone.now().date(),
        status__in=['pending', 'confirmed']
    )
    
    # Include cancelled appointments in the dashboard (show last 10 cancelled)
    cancelled_appointments = user_appointments.filter(status='cancelled').order_by('-cancelled_at')[:5]
    
    completed_appointments = user_appointments.filter(status='completed')
    cancelled_count = user_appointments.filter(status='cancelled').count()
    
    # Count services booked
    services_booked = user_appointments.values('services').count()
    
    context = {
        'appointments': upcoming_appointments[:10],  # Show next 10 upcoming
        'cancelled_appointments': cancelled_appointments,  # Show recent cancelled
        'upcoming_count': upcoming_appointments.count(),
        'completed_count': completed_appointments.count(),
        'cancelled_count': cancelled_count,
        'services_booked': services_booked,
    }
    
    return render(request, 'dashboard.html', context)


# 🔹 ADMIN DASHBOARD (staff only)

@login_required

@staff_member_required

def home(request):

    context = {

        "appointments_count": Appointment.objects.count(),

        "staff_count": Staff.objects.count(),

        "services_count": Service.objects.count(),

        "title": "Dashboard",

    }

    return render(request, "admin/booking/dashboard.html", context)

