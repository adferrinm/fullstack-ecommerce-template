"""
Order model - represents a customer order.
"""

from django.db import models
from decimal import Decimal
from apps.core.models import TimestampedModel
from apps.core.utils.slug import generate_order_number


class Order(TimestampedModel):
    """
    Order model representing a customer purchase.
    Contains order items, pricing, addresses, and payment information.
    """

    # Order status choices
    class OrderStatus(models.TextChoices):
        PENDING = "PENDING", "Pending"
        PAID = "PAID", "Paid"
        PROCESSING = "PROCESSING", "Processing"
        SHIPPED = "SHIPPED", "Shipped"
        DELIVERED = "DELIVERED", "Delivered"
        CANCELLED = "CANCELLED", "Cancelled"
        REFUNDED = "REFUNDED", "Refunded"

    # Payment status choices
    class PaymentStatus(models.TextChoices):
        PENDING = "PENDING", "Pending"
        PAID = "PAID", "Paid"
        FAILED = "FAILED", "Failed"
        REFUNDED = "REFUNDED", "Refunded"

    # Order identification
    order_number = models.CharField(
        max_length=50,
        unique=True,
        db_index=True,
        help_text="Human-readable order number",
    )

    # Customer relationship
    customer = models.ForeignKey(
        "customers.Customer",
        on_delete=models.PROTECT,
        related_name="orders",
        help_text="Customer who placed the order",
    )

    # Order status
    status = models.CharField(
        max_length=20,
        choices=OrderStatus.choices,
        default=OrderStatus.PENDING,
        db_index=True,
    )

    payment_status = models.CharField(
        max_length=20,
        choices=PaymentStatus.choices,
        default=PaymentStatus.PENDING,
        db_index=True,
    )

    # Pricing breakdown
    subtotal = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal("0.00"),
        help_text="Sum of all item prices",
    )

    tax = models.DecimalField(
        max_digits=10, decimal_places=2, default=Decimal("0.00"), help_text="Tax amount"
    )

    shipping_cost = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal("0.00"),
        help_text="Shipping cost",
    )

    discount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal("0.00"),
        help_text="Discount amount",
    )

    total = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal("0.00"),
        help_text="Total order amount",
    )

    # Address snapshots (JSON for flexibility)
    shipping_address = models.JSONField(
        help_text="Shipping address snapshot at time of order"
    )

    billing_address = models.JSONField(
        help_text="Billing address snapshot at time of order"
    )

    # Payment information
    payment_method = models.CharField(
        max_length=50,
        blank=True,
        help_text="Payment method used (e.g., 'stripe', 'paypal')",
    )

    payment_transaction_id = models.CharField(
        max_length=255, blank=True, help_text="Transaction ID from payment gateway"
    )

    # Customer notes
    notes = models.TextField(
        blank=True, help_text="Customer notes or special instructions"
    )

    # Internal notes
    admin_notes = models.TextField(
        blank=True, help_text="Internal admin notes (not visible to customer)"
    )

    # Timestamps
    placed_at = models.DateTimeField(
        auto_now_add=True, help_text="When the order was placed"
    )

    paid_at = models.DateTimeField(
        null=True, blank=True, help_text="When the order was paid"
    )

    shipped_at = models.DateTimeField(
        null=True, blank=True, help_text="When the order was shipped"
    )

    delivered_at = models.DateTimeField(
        null=True, blank=True, help_text="When the order was delivered"
    )

    class Meta:
        db_table = "orders"
        ordering = ["-placed_at"]
        verbose_name = "Order"
        verbose_name_plural = "Orders"
        indexes = [
            models.Index(fields=["order_number"]),
            models.Index(fields=["customer", "-placed_at"]),
            models.Index(fields=["status", "-placed_at"]),
            models.Index(fields=["payment_status"]),
        ]

    def __str__(self):
        return f"Order {self.order_number} - {self.customer.email}"

    def save(self, *args, **kwargs):
        """
        Auto-generate order number if not provided.
        """
        if not self.order_number:
            self.order_number = generate_order_number()
        super().save(*args, **kwargs)

    @property
    def item_count(self):
        """
        Get total number of items in order.
        """
        return sum(item.quantity for item in self.items.all())

    @property
    def can_cancel(self):
        """
        Check if order can be cancelled.
        """
        return self.status in [
            self.OrderStatus.PENDING,
            self.OrderStatus.PAID,
            self.OrderStatus.PROCESSING,
        ]

    @property
    def can_refund(self):
        """
        Check if order can be refunded.
        """
        return self.payment_status == self.PaymentStatus.PAID and self.status not in [
            self.OrderStatus.REFUNDED,
            self.OrderStatus.CANCELLED,
        ]

    def calculate_total(self):
        """
        Calculate and update order total.
        """
        self.total = self.subtotal + self.tax + self.shipping_cost - self.discount
        return self.total
