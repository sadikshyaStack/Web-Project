from django.core.management.base import BaseCommand
from django.core.mail import send_mail
from django.conf import settings
from datetime import datetime, timedelta
import os


class Command(BaseCommand):
    help = 'Send email notifications for login page visits'

    def handle(self, *args, **options):
        # This command can be called to send login notifications
        # In practice, this would be triggered by actual login page visits
        
        try:
            send_mail(
                subject="🔐 Login Page Visit - Glamour Touch",
                message=(
                    f"Dear Admin,\n\n"
                    f"🔐 LOGIN PAGE ACTIVITY 🔐\n\n"
                    f"Someone has visited the login page:\n"
                    f"URL: http://127.0.0.1:8000/login/\n"
                    f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
                    f"This is an automated notification to track login page activity.\n\n"
                    f"💡 Note: If you're seeing frequent notifications, this indicates\n"
                    f"active user interest in accessing your beauty parlour system.\n\n"
                    f"Regards,\n"
                    f"Glamour Touch System"
                ),
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[settings.ADMIN_EMAIL],
                fail_silently=True,
            )
            
            self.stdout.write(
                self.style.SUCCESS('Login page visit notification sent successfully!')
            )
            
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'Failed to send login notification: {str(e)}')
            )
