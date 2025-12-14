"""
Cart model for shopping cart functionality.
"""

from django.db import models
from django.utils import timezone
from datetime import timedelta
from apps.core.models import TimestampedModel


class Cart(TimestampedModel):
    """
    Shopping cart model.
    Supports both anonymous (session-based) and authenticated user carts.
    """

    # Session key for anonymous users
    session_key = models.CharField(
        max_length=255,
        db_index=True,
        null=True,
        blank=True,
        help_text="Session key for anonymous carts",
    )

    # User relationship (null for anonymous users)
    customer = models.ForeignKey(
        "customers.Customer",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="carts",
        help_text="Authenticated customer (null for anonymous)",
    )

    # Expiration
    expires_at = models.DateTimeField(help_text="Cart expiration date (for cleanup)")

    class Meta:
        db_table = "carts"
        ordering = ["-created_at"]
        verbose_name = "Cart"
        verbose_name_plural = "Carts"
        indexes = [
            models.Index(fields=["session_key"]),
            models.Index(fields=["customer"]),
            models.Index(fields=["expires_at"]),
        ]

    def __str__(self):
        if self.customer:
            return f"Cart for {self.customer.email}"
        return f"Anonymous cart ({self.session_key[:8]}...)"

    def save(self, *args, **kwargs):
        """
        Auto-set expiration date if not provided (30 days from now).
        """
        if not self.expires_at:
            self.expires_at = timezone.now() + timedelta(days=30)
        super().save(*args, **kwargs)

    @property
    def is_expired(self):
        """
        Check if cart has expired.
        """
        return timezone.now() > self.expires_at

    @property
    def item_count(self):
        """
        Get total number of items in cart.
        """
        return sum(item.quantity for item in self.items.all())

    @property
    def subtotal(self):
        """
        Calculate cart subtotal (sum of all item totals).
        """
        return sum(item.total for item in self.items.all())

    def clear(self):
        """
        Remove all items from cart.
        """
        self.items.all().delete()

    def refresh_expiration(self):
        """
        Extend cart expiration by 30 days.
        """
        self.expires_at = timezone.now() + timedelta(days=30)
        self.save(update_fields=["expires_at"])
