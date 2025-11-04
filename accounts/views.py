from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib import messages
from django.utils import timezone
from django.core.mail import send_mail
from django.conf import settings
from django.http import JsonResponse
from django.db import IntegrityError
from datetime import timedelta
import random
from .models import CustomUser, OTPVerification
from .forms import LoginForm, CustomPasswordResetForm, CustomSetPasswordForm

# ---------------- Helper Functions ----------------

def generate_otp():
    return str(random.randint(100000, 999999))

def send_otp_email(email, otp):
    subject = "Verify your email - Eco-Tech"
    message = f"Your OTP is {otp}. It expires in 5 minutes."
    send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [email], fail_silently=False)

def cleanup_expired_otps():
    OTPVerification.objects.filter(expires_at__lt=timezone.now(), is_used=False).delete()

def validate_registration_data(username, email, password1, password2):
    errors = []
    if not all([username, email, password1, password2]):
        errors.append('All fields are required.')
    if password1 != password2:
        errors.append('Passwords do not match.')
    if len(password1) < 8:
        errors.append('Password must be at least 8 characters.')
    if CustomUser.objects.filter(username=username, username_verified=True).exists():
        errors.append('Username already taken.')
    if CustomUser.objects.filter(email=email, email_verified=True).exists():
        errors.append('Email already registered.')
    return errors

def clear_registration_session(request):
    """Safely remove temporary registration session data without triggering SessionInterrupted."""
    keys = ['registration_data', 'register_email', 'otp_created_at']
    for key in keys:
        if key in request.session:
            try:
                request.session.pop(key)
            except Exception:
                pass

# ---------------- Views ----------------

from django.shortcuts import render, redirect
from django.contrib import messages
from django.utils import timezone
from datetime import timedelta
from .models import CustomUser, OTPVerification
from .utils import generate_otp, send_otp_email, cleanup_expired_otps, validate_registration_data

def register(request):
    if request.user.is_authenticated:
        return redirect('home')

    # Cleanup expired OTPs
    cleanup_expired_otps()

    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip().lower()
        phone_number = request.POST.get('phone_number', '').strip()
        password1 = request.POST.get('password1', '')
        password2 = request.POST.get('password2', '')

        # Validate input
        errors = validate_registration_data(username, email, password1, password2)
        if errors:
            for e in errors:
                messages.error(request, e)
            return render(request, 'accounts/register.html')  # POST values will refill form

        # Remove old OTPs for this email
        OTPVerification.objects.filter(email=email).delete()

        # Generate new OTP
        otp = generate_otp()
        OTPVerification.objects.create(
            email=email,
            otp=otp,
            expires_at=timezone.now() + timedelta(minutes=5)
        )

        # Store registration data temporarily in session
        request.session['registration_data'] = {
            'username': username,
            'email': email,
            'phone_number': phone_number,
            'password': password1
        }
        request.session['register_email'] = email
        request.session['otp_created_at'] = timezone.now().isoformat()

        # Send OTP email
        send_otp_email(email, otp)

        messages.success(request, 'OTP sent to your email. Please verify to complete registration.')
        return redirect('verify_otp')

    # GET request
    return render(request, 'accounts/register.html')

from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.contrib import messages
from django.utils import timezone
from .models import CustomUser, OTPVerification
from django.db import IntegrityError

def verify_otp(request):
    """Verify OTP and create user safely."""
    # Get registration session info
    email = request.session.get('register_email')
    registration_data = request.session.get('registration_data')

    if not email or not registration_data:
        messages.error(request, "Registration session expired. Please register again.")
        return redirect('register')

    # Clean expired OTPs
    OTPVerification.objects.filter(expires_at__lt=timezone.now(), is_used=False).delete()

    if request.method == 'POST':
        otp_entered = request.POST.get('otp', '').strip()

        if not otp_entered.isdigit() or len(otp_entered) != 6:
            messages.error(request, "Please enter a valid 6-digit OTP.")
            return redirect('verify_otp')

        try:
            # Get valid OTP record
            otp_record = OTPVerification.objects.get(
                email=email,
                otp=otp_entered,
                is_used=False,
                expires_at__gt=timezone.now()
            )

            # Prevent duplicates
            if CustomUser.objects.filter(email=email, email_verified=True).exists():
                messages.error(request, "An account with this email already exists. Please login.")
                return redirect('login')

            if CustomUser.objects.filter(username=registration_data['username'], username_verified=True).exists():
                messages.error(request, "Username already taken. Please try a different username.")
                return redirect('register')

            # Delete unverified duplicates
            CustomUser.objects.filter(email=email, email_verified=False).delete()
            CustomUser.objects.filter(username=registration_data['username'], username_verified=False).delete()

            # Create the user safely
            user = CustomUser.objects.create_user(
                username=registration_data['username'],
                email=registration_data['email'],
                password=registration_data['password'],
                phone_number=registration_data.get('phone_number', ''),
                email_verified=True,
                username_verified=True,
                verified_at=timezone.now()
            )

            # Mark OTP as used
            otp_record.is_used = True
            otp_record.save()

            # Auto-login
            user.backend = 'django.contrib.auth.backends.ModelBackend'
            login(request, user)

            # Clear registration session AFTER login
            for key in ['registration_data', 'register_email', 'otp_created_at']:
                request.session.pop(key, None)

            messages.success(request, f"Welcome {user.username}! Your account has been verified.")
            return redirect('home')

        except OTPVerification.DoesNotExist:
            messages.error(request, "Invalid or expired OTP. Please request a new OTP.")
        except IntegrityError:
            messages.error(request, "This email or username is already registered. Please login or choose another.")

    # Get latest valid OTP expiry for countdown
    try:
        otp_record = OTPVerification.objects.filter(
            email=email, is_used=False, expires_at__gt=timezone.now()
        ).latest('created_at')
        expiry_timestamp = int(otp_record.expires_at.timestamp() * 1000)
    except OTPVerification.DoesNotExist:
        messages.error(request, "No active OTP found. Please register again.")
        return redirect('register')

    return render(request, 'accounts/verify_otp.html', {
        'expiry_timestamp': expiry_timestamp
    })


def resend_otp(request):
    if request.method != 'POST':
        return JsonResponse({'success': False})
    email = request.session.get('register_email')
    registration_data = request.session.get('registration_data')
    if not email or not registration_data:
        return JsonResponse({'success': False, 'message': 'Session expired'})

    # Delete previous OTPs
    OTPVerification.objects.filter(email=email).delete()
    otp = generate_otp()
    OTPVerification.objects.create(
        email=email,
        otp=otp,
        expires_at=timezone.now() + timedelta(minutes=5)
    )
    send_otp_email(email, otp)
    request.session['otp_created_at'] = timezone.now().isoformat()
    return JsonResponse({'success': True, 'message': 'OTP resent successfully'})


def user_login(request):
    if request.user.is_authenticated:
        return redirect('home')
    form = LoginForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        identifier = form.cleaned_data['email_or_username']
        password = form.cleaned_data['password']
        try:
            user = CustomUser.objects.get(email=identifier) if '@' in identifier else CustomUser.objects.get(username=identifier)
            if user.check_password(password):
                if user.email_verified and user.username_verified:
                    user.backend = 'django.contrib.auth.backends.ModelBackend'
                    login(request, user)
                    return redirect('home')
                messages.error(request, 'Please verify your email and username first.')
            else:
                messages.error(request, 'Invalid password.')
        except CustomUser.DoesNotExist:
            messages.error(request, 'User not found.')
    return render(request, 'accounts/login.html', {'form': form})


def user_logout(request):
    logout(request)
    messages.success(request, 'Logged out successfully.')
    return redirect('login')
