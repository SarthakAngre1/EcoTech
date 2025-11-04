# accounts/utils.py
import random
from django.utils import timezone
from django.core.mail import send_mail
from django.conf import settings
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from .models import OTPVerification, CustomUser

# -------------------
# OTP & Registration Helpers
# -------------------

def generate_otp():
    """Generate a random 6-digit OTP as string."""
    return str(random.randint(100000, 999999))

def cleanup_expired_otps():
    """Delete expired OTPs from DB."""
    OTPVerification.objects.filter(expires_at__lt=timezone.now()).delete()

def validate_registration_data(username, email, password1, password2):
    """Validate registration input and return a list of errors."""
    errors = []
    if not all([username, email, password1, password2]):
        errors.append("All fields are required.")
    if password1 != password2:
        errors.append("Passwords do not match.")
    if len(password1) < 8:
        errors.append("Password must be at least 8 characters.")
    if CustomUser.objects.filter(username=username, username_verified=True).exists():
        errors.append("Username already taken.")
    if CustomUser.objects.filter(email=email, email_verified=True).exists():
        errors.append("Email already registered.")
    return errors

# -------------------
# Email Functions
# -------------------
# accounts/utils.py
from django.core.mail import send_mail
from django.conf import settings
from django.template.loader import render_to_string
from django.utils.html import strip_tags

def send_otp_email(email, otp_code, purpose='registration'):
    """
    Send OTP email to user
    """
    if purpose == 'registration':
        subject = 'Verify Your Email - OTP Required'
        template = 'accounts/registration_otp.html'  # <-- fixed path
    else:
        subject = 'Password Reset OTP'
        template = 'accounts/password_reset_otp.html'  # adjust if needed
    
    context = {
        'email': email,
        'otp_code': otp_code,
        'purpose': purpose
    }
    
    html_message = render_to_string(template, context)
    plain_message = strip_tags(html_message)
    
    send_mail(
        subject=subject,
        message=plain_message,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[email],
        html_message=html_message,
        fail_silently=False,
    )

def send_password_reset_email(email, reset_link):
    """
    Send password reset email with link
    """
    subject = 'Password Reset Request'
    template = 'accounts/email/password_reset.html'
    
    context = {
        'email': email,
        'reset_link': reset_link
    }
    
    html_message = render_to_string(template, context)
    plain_message = strip_tags(html_message)
    
    send_mail(
        subject=subject,
        message=plain_message,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[email],
        html_message=html_message,
        fail_silently=False,
    )
