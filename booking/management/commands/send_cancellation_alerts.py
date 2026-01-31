from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
from django.core.mail import send_mail
from django.conf import settings
from booking.models import Appointment


class Command(BaseCommand):
    help = 'Send alerts for cancelled or changed appointments'

    def handle(self, *args, **options):
        now = timezone.now()
        
        # Find appointments cancelled in the last hour
        one_hour_ago = now - timedelta(hours=1)
        
        cancelled_appointments = Appointment.objects.filter(
            status='cancelled',
            cancelled_at__gte=one_hour_ago,
            cancelled_reason='Cancelled by customer'
        )
        
        sent_count = 0
        
        for appointment in cancelled_appointments:
            try:
                # Send alert to admin about cancellation
                send_mail(
                    subject=f"🚨 APPOINTMENT CANCELLED - {appointment.name}",
                    message=(
                        f"Dear Admin,\n\n"
                        f"URGENT: An appointment has been cancelled by the customer.\n\n"
                        f"🚨 CANCELLATION DETAILS 🚨\n\n"
                        f"Customer Information:\n"
                        f"Name: {appointment.name}\n"
                        f"Email: {appointment.email}\n"
                        f"Phone: {appointment.phone}\n\n"
                        f"Cancelled Appointment Details:\n"
                        f"Date: {appointment.appointment_date}\n"
                        f"Time: {appointment.appointment_time}\n"
                        f"Cancelled at: {appointment.cancelled_at.strftime('%Y-%m-%d %H:%M:%S')}\n"
                        f"Reason: {appointment.cancelled_reason}\n\n"
                        f"Staff: {appointment.staff.user.get_full_name if appointment.staff else 'Not assigned'}\n\n"
                        f"Services: {', '.join([service.name for service in appointment.services.all()])}\n\n"
                        f"⚡ ACTION REQUIRED ⚡\n"
                        f"• The time slot is now available for other bookings\n"
                        f"• Update your schedule if needed\n"
                        f"• Contact customer if follow-up is required\n\n"
                        f"Regards,\n"
                        f"Glamour Touch System"
                    ),
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[settings.ADMIN_EMAIL],
                    fail_silently=True,
                )
                
                # Send confirmation to customer
                send_mail(
                    subject=f"Appointment Cancelled - Glamour Touch",
                    message=(
                        f"Dear {appointment.name},\n\n"
                        f"Your appointment has been successfully cancelled.\n\n"
                        f"Cancelled Appointment Details:\n"
                        f"Date: {appointment.appointment_date}\n"
                        f"Time: {appointment.appointment_time}\n"
                        f"Cancelled at: {appointment.cancelled_at.strftime('%Y-%m-%d %H:%M:%S')}\n\n"
                        f"We hope to see you again soon!\n\n"
                        f"To book a new appointment, visit:\n"
                        f"http://127.0.0.1:8000/appointments/\n\n"
                        f"Best regards,\n"
                        f"Glamour Touch Team"
                    ),
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[appointment.email],
                    fail_silently=True,
                )
                
                sent_count += 1
                self.stdout.write(
                    self.style.SUCCESS(f'Cancellation alert sent for appointment #{appointment.id} - {appointment.name}')
                )
                
            except Exception as e:
                self.stdout.write(
                    self.style.ERROR(f'Failed to send cancellation alert for appointment #{appointment.id}: {str(e)}')
                )
        
        self.stdout.write(
            self.style.SUCCESS(f'Successfully sent {sent_count} cancellation alerts')
        )
