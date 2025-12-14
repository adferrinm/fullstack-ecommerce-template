"""
Address model for customer shipping and billing addresses.
"""

from django.db import models
from apps.core.models import TimestampedModel


class Address(TimestampedModel):
    """
    Customer address model.
    Can be used for both shipping and billing addresses.
    """

    customer = models.ForeignKey(
        "customers.Customer", on_delete=models.CASCADE, related_name="addresses"
    )

    # Address label
    label = models.CharField(
        max_length=50, blank=True, help_text="Address label (e.g., 'Home', 'Office')"
    )

    # Contact information
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    company = models.CharField(max_length=100, blank=True)
    phone = models.CharField(max_length=20, blank=True)

    # Address fields
    address_line_1 = models.CharField(max_length=255)
    address_line_2 = models.CharField(max_length=255, blank=True)
    city = models.CharField(max_length=100)
    state = models.CharField(
        max_length=100, blank=True, help_text="State/Province/Region"
    )
    postal_code = models.CharField(max_length=20)
    country = models.CharField(
        max_length=2, help_text="ISO 3166-1 alpha-2 country code (e.g., 'US', 'ES')"
    )

    # Default flags
    is_default_shipping = models.BooleanField(
        default=False, help_text="Use as default shipping address"
    )
    is_default_billing = models.BooleanField(
        default=False, help_text="Use as default billing address"
    )

    class Meta:
        db_table = "addresses"
        verbose_name = "Address"
        verbose_name_plural = "Addresses"
        ordering = ["-is_default_shipping", "-is_default_billing", "-created_at"]

    def __str__(self):
        label = f" ({self.label})" if self.label else ""
        return f"{self.full_name}{label} - {self.city}, {self.country}"

    def save(self, *args, **kwargs):
        """
        Ensure only one default shipping and one default billing address per customer.
        """
        if self.is_default_shipping:
            # Unset other default shipping addresses for this customer
            Address.objects.filter(
                customer=self.customer, is_default_shipping=True
            ).exclude(id=self.id).update(is_default_shipping=False)

        if self.is_default_billing:
            # Unset other default billing addresses for this customer
            Address.objects.filter(
                customer=self.customer, is_default_billing=True
            ).exclude(id=self.id).update(is_default_billing=False)

        super().save(*args, **kwargs)

    @property
    def full_name(self):
        """
        Get full name from address.
        """
        return f"{self.first_name} {self.last_name}".strip()

    def to_dict(self):
        """
        Convert address to dictionary (useful for order snapshots).
        """
        return {
            "label": self.label,
            "first_name": self.first_name,
            "last_name": self.last_name,
            "company": self.company,
            "phone": self.phone,
            "address_line_1": self.address_line_1,
            "address_line_2": self.address_line_2,
            "city": self.city,
            "state": self.state,
            "postal_code": self.postal_code,
            "country": self.country,
        }
