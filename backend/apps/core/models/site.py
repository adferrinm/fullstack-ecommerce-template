"""
Site configuration model.
Stores global settings for the e-commerce installation.
This is a singleton model - only one instance should exist per deployment.
"""

from django.db import models
from django.core.validators import MinValueValidator
from decimal import Decimal


class SiteConfiguration(models.Model):
    """
    Global configuration for the e-commerce site.
    Stores settings like site name, currency, tax rates, etc.

    This should be a singleton - only one record should exist.
    """

    # Basic site information
    site_name = models.CharField(max_length=255, default="My E-commerce Store")
    site_description = models.TextField(blank=True)
    site_url = models.URLField(
        help_text="Base URL of the site (e.g., https://mystore.com)"
    )

    # Contact information
    contact_email = models.EmailField()
    contact_phone = models.CharField(max_length=50, blank=True)

    # Business settings
    currency = models.CharField(
        max_length=3,
        default="USD",
        help_text="ISO 4217 currency code (e.g., USD, EUR, GBP)",
    )
    default_tax_rate = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=Decimal("0.00"),
        validators=[MinValueValidator(Decimal("0.00"))],
        help_text="Default tax rate as percentage (e.g., 10.50 for 10.5%)",
    )

    # E-commerce settings
    allow_guest_checkout = models.BooleanField(
        default=True, help_text="Allow users to checkout without creating an account"
    )
    require_email_verification = models.BooleanField(
        default=False, help_text="Require email verification for new accounts"
    )

    # Additional settings (JSON for flexibility)
    extra_settings = models.JSONField(
        default=dict,
        blank=True,
        help_text="Additional custom settings (payment gateways, shipping, etc.)",
    )

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "site_configuration"
        verbose_name = "Site Configuration"
        verbose_name_plural = "Site Configuration"

    def __str__(self):
        return f"Configuration for {self.site_name}"

    def save(self, *args, **kwargs):
        """
        Ensure only one instance exists (singleton pattern).
        """
        self.pk = 1
        super().save(*args, **kwargs)

    @classmethod
    def get_config(cls):
        """
        Get the singleton configuration instance.
        Creates one if it doesn't exist.
        """
        config, created = cls.objects.get_or_create(pk=1)
        return config
