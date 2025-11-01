"""
Signals for core app.
"""
from django.db.models.signals import post_save
from django.dispatch import receiver
from django_otp.models import TOTPDevice
from .models import User


@receiver(post_save, sender=User)
def user_post_save(sender, instance, created, **kwargs):
    """Handle user post-save actions."""
    if created and instance.otp_enabled:
        # Create TOTP device for 2FA
        device, _ = TOTPDevice.objects.get_or_create(
            user=instance,
            defaults={'name': 'default'}
        )


