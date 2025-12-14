"""
Customer model - extends Django's User model.
"""

from django.db import models
from django.contrib.auth.models import User
from apps.core.models import TimestampedModel


class Customer(TimestampedModel):
    """
    Customer profile extending Django's User model.
    Stores additional customer information beyond authentication.
    """

    user = models.OneToOneField(
        User, on_delete=models.CASCADE, related_name="customer_profile", unique=True
    )

    # Contact information
    phone = models.CharField(
        max_length=20, blank=True, help_text="Customer phone number"
    )

    # Personal information
    date_of_birth = models.DateField(
        null=True, blank=True, help_text="Customer date of birth"
    )

    # Marketing preferences
    accepts_marketing = models.BooleanField(
        default=False, help_text="Whether customer accepts marketing communications"
    )

    # Additional data
    metadata = models.JSONField(
        default=dict, blank=True, help_text="Additional customer metadata"
    )

    class Meta:
        db_table = "customers"
        verbose_name = "Customer"
        verbose_name_plural = "Customers"

    def __str__(self):
        return f"{self.user.get_full_name() or self.user.email}"

    @property
    def full_name(self):
        """
        Get customer's full name.
        """
        return self.user.get_full_name() or self.user.email

    @property
    def email(self):
        """
        Get customer's email.
        """
        return self.user.email

    def get_default_shipping_address(self):
        """
        Get default shipping address.
        """
        return self.addresses.filter(is_default_shipping=True).first()

    def get_default_billing_address(self):
        """
        Get default billing address.
        """
        return self.addresses.filter(is_default_billing=True).first()
