from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser, OTPVerification


@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    list_display = (
        'email', 'username', 'phone_number',
        'email_verified', 'username_verified',
        'is_staff'
    )
    list_filter = (
        'email_verified', 'username_verified',
        'is_staff', 'is_superuser'
    )
    fieldsets = UserAdmin.fieldsets + (
        ('Custom Fields', {
            'fields': (
                'phone_number',
                'email_verified',
                'username_verified',
                'verified_at',
            )
        }),
    )
    readonly_fields = ('verified_at',)


@admin.register(OTPVerification)
class OTPVerificationAdmin(admin.ModelAdmin):
    list_display = ('email', 'otp', 'created_at', 'expires_at', 'is_used')
    list_filter = ('is_used', 'created_at')
    readonly_fields = ('created_at', 'expires_at')
