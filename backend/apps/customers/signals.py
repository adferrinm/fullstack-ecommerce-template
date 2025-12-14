"""
Customer signals.
"""

from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.models import User
from apps.customers.models import Customer


@receiver(post_save, sender=User)
def create_customer_profile(sender, instance, created, **kwargs):
    """
    Automatically create a Customer profile when a User is created.
    """
    if created:
        Customer.objects.get_or_create(user=instance)


@receiver(post_save, sender=User)
def save_customer_profile(sender, instance, **kwargs):
    """
    Save Customer profile when User is saved.
    """
    if hasattr(instance, "customer_profile"):
        instance.customer_profile.save()
