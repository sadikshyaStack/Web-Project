from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
from django.core.mail import send_mail
from django.conf import settings
from booking.models import Appointment


class Command(BaseCommand):
    help = 'Send email reminders for appointments 30 minutes before they start'

    def handle(self, *args, **options):
        now = timezone.now()
        reminder_time = now + timedelta(minutes=30)
        
        # Find appointments that start in 30 minutes (±2 minutes window)
        start_window = reminder_time - timedelta(minutes=2)
        end_window = reminder_time + timedelta(minutes=2)
        
        # Get confirmed appointments for reminder
        appointments = Appointment.objects.filter(
            status='confirmed',
            appointment_date=reminder_time.date(),
            appointment_time__gte=start_window.time(),
            appointment_time__lte=end_window.time()
        )
        
        sent_count = 0
        
        for appointment in appointments:
            try:
                # Send reminder to customer
                send_mail(
                    subject=f"Appointment Reminder - Glamour Touch",
                    message=(
                        f"Dear {appointment.name},\n\n"
                        f"This is a friendly reminder about your upcoming appointment at Glamour Touch.\n\n"
                        f"📅 Date: {appointment.appointment_date}\n"
                        f"⏰ Time: {appointment.appointment_time}\n"
                        f"📍 Location: Glamour Touch Salon\n\n"
                        f"Please arrive at least 10 minutes before your scheduled time.\n\n"
                        f"If you need to cancel or reschedule, please visit your dashboard:\n"
                        f"http://127.0.0.1:8000/dashboard/\n\n"
                        f"We look forward to serving you!\n\n"
                        f"Best regards,\n"
                        f"Glamour Touch Team"
                    ),
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[appointment.email],
                    fail_silently=True,
                )
                
                # Send reminder to admin
                send_mail(
                    subject=f"Upcoming Appointment - {appointment.name}",
                    message=(
                        f"Dear Admin,\n\n"
                        f"Reminder: An appointment is scheduled to start in 30 minutes.\n\n"
                        f"Customer Details:\n"
                        f"Name: {appointment.name}\n"
                        f"Email: {appointment.email}\n"
                        f"Phone: {appointment.phone}\n\n"
                        f"Appointment Details:\n"
                        f"Date: {appointment.appointment_date}\n"
                        f"Time: {appointment.appointment_time}\n"
                        f"Staff: {appointment.staff.user.get_full_name if appointment.staff else 'Not assigned'}\n\n"
                        f"Services: {', '.join([service.name for service in appointment.services.all()])}\n\n"
                        f"Please ensure everything is ready for the appointment.\n\n"
                        f"Regards,\n"
                        f"Glamour Touch System"
                    ),
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[settings.ADMIN_EMAIL],
                    fail_silently=True,
                )
                
                sent_count += 1
                self.stdout.write(
                    self.style.SUCCESS(f'Reminder sent for appointment #{appointment.id} - {appointment.name}')
                )
                
            except Exception as e:
                self.stdout.write(
                    self.style.ERROR(f'Failed to send reminder for appointment #{appointment.id}: {str(e)}')
                )
        
        self.stdout.write(
            self.style.SUCCESS(f'Successfully sent {sent_count} appointment reminders')
        )
