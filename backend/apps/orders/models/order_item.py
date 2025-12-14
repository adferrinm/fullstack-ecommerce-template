"""
Order item model - individual items in an order.
"""

from django.db import models
from apps.core.models import TimestampedModel


class OrderItem(TimestampedModel):
    """
    Individual item in an order.
    Stores a snapshot of product information at the time of purchase.
    """

    order = models.ForeignKey(
        "orders.Order", on_delete=models.CASCADE, related_name="items"
    )

    product = models.ForeignKey(
        "catalog.Product",
        on_delete=models.PROTECT,
        related_name="order_items",
        help_text="Product reference (protected from deletion)",
    )

    variant = models.ForeignKey(
        "catalog.ProductVariant",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="order_items",
        help_text="Product variant (if applicable)",
    )

    quantity = models.PositiveIntegerField(default=1)

    # Price snapshot at time of purchase
    unit_price = models.DecimalField(
        max_digits=10, decimal_places=2, help_text="Unit price at time of purchase"
    )

    subtotal = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        help_text="Total for this item (quantity * unit_price)",
    )

    # Product snapshot (for historical reference)
    product_snapshot = models.JSONField(
        default=dict, help_text="Product details snapshot (name, sku, image, etc.)"
    )

    class Meta:
        db_table = "order_items"
        ordering = ["created_at"]
        verbose_name = "Order Item"
        verbose_name_plural = "Order Items"
        indexes = [
            models.Index(fields=["order", "product"]),
        ]

    def __str__(self):
        if self.variant:
            return f"{self.product.name} - {self.variant.name} x{self.quantity}"
        return f"{self.product.name} x{self.quantity}"

    def save(self, *args, **kwargs):
        """
        Calculate subtotal and create product snapshot.
        """
        # Calculate subtotal
        self.subtotal = self.unit_price * self.quantity

        # Create product snapshot if not exists
        if not self.product_snapshot:
            self.product_snapshot = {
                "name": self.product.name,
                "sku": self.variant.sku if self.variant else self.product.sku,
                "variant_name": self.variant.name if self.variant else None,
                "variant_attributes": self.variant.attributes if self.variant else {},
            }

            # Add primary image if available
            primary_image = self.product.get_primary_image()
            if primary_image:
                self.product_snapshot["image"] = primary_image.image.url

        super().save(*args, **kwargs)

    @property
    def display_name(self):
        """
        Get display name for the item.
        """
        name = self.product_snapshot.get("name", self.product.name)
        variant_name = self.product_snapshot.get("variant_name")

        if variant_name:
            return f"{name} - {variant_name}"
        return name
