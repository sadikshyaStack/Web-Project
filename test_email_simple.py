#!/usr/bin/env python
import os
import django

# Set up Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'salon_project.settings')
django.setup()

from django.core.mail import send_mail
from django.conf import settings

print("=" * 50)
print("TESTING EMAIL CONFIGURATION")
print("=" * 50)

print(f"Email Host: {settings.EMAIL_HOST}")
print(f"Email Port: {settings.EMAIL_PORT}")
print(f"Email User: {settings.EMAIL_HOST_USER}")
print(f"From Email: {settings.DEFAULT_FROM_EMAIL}")
print(f"Use TLS: {settings.EMAIL_USE_TLS}")

print("\n" + "=" * 50)
print("SENDING TEST EMAIL...")
print("=" * 50)

try:
    send_mail(
        subject='Test Email - Glamour Touch',
        message=(
            'This is a test email from Glamour Touch Salon.\n\n'
            'If you receive this, email configuration is working!\n\n'
            'Best regards,\n'
            'Glamour Touch Team'
        ),
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=['admin@glamourtouchnepal.com'],
        fail_silently=False,  # Set to False to see errors
    )
    print("SUCCESS: Email sent successfully!")
    
except Exception as e:
    print(f"ERROR: Email failed to send: {str(e)}")
    print("\nPossible issues:")
    print("1. Gmail app password not configured correctly")
    print("2. Gmail account blocking less secure apps")
    print("3. Network connectivity issues")
    print("4. Incorrect email settings")

print("\n" + "=" * 50)
print("EMAIL TEST COMPLETE")
print("=" * 50)
