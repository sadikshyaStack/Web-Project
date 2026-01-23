from django.core.mail import send_mail
from django.conf import settings
from .models import OTP
from django.contrib.auth import get_user_model

User = get_user_model()

def send_otp_email(user_email, otp_code):
    subject = 'Your OTP Code'
    message = f'Your OTP code is: {otp_code}. It will expire in 5 minutes.'
    from_email = settings.DEFAULT_FROM_EMAIL
    recipient_list = [user_email]

    send_mail(subject, message, from_email, recipient_list)

def generate_and_send_otp(user):
    otp_code = OTP.generate_otp()
    otp = OTP.objects.create(user=user, otp_code=otp_code)
    send_otp_email(user.email, otp_code)
    return otp
