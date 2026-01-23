from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.utils import timezone
from .models import OTP
from .utils import generate_and_send_otp

User = get_user_model()

def forgot_password(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        try:
            user = User.objects.get(email=email)
            generate_and_send_otp(user)
            messages.success(request, 'OTP sent to your email.')
            return redirect('verify-otp')
        except User.DoesNotExist:
            messages.error(request, 'User with this email does not exist.')
    return render(request, 'auth/forgot_password.html')

def verify_otp(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        otp_code = request.POST.get('otp')
        try:
            user = User.objects.get(email=email)
            otp = OTP.objects.filter(user=user, otp_code=otp_code).first()
            if otp and not otp.is_expired():
                otp.delete()  # OTP used, delete it
                request.session['reset_email'] = email
                return redirect('reset-password')
            else:
                messages.error(request, 'Invalid or expired OTP.')
        except User.DoesNotExist:
            messages.error(request, 'User not found.')
    return render(request, 'auth/verify_otp.html')

def reset_password(request):
    if 'reset_email' not in request.session:
        return redirect('forgot-password')

    if request.method == 'POST':
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')
        if password == confirm_password:
            email = request.session['reset_email']
            user = User.objects.get(email=email)
            user.set_password(password)
            user.save()
            del request.session['reset_email']
            messages.success(request, 'Password reset successfully.')
            return redirect('login')
        else:
            messages.error(request, 'Passwords do not match.')
    return render(request, 'auth/reset_password.html')
