"""
Product variant model for products with options (size, color, etc.).
"""

from django.db import models
from apps.core.models import TimestampedModel
from apps.core.utils.slug import generate_random_string


class ProductVariant(TimestampedModel):
    """
    Product variant model.
    Represents different variations of a product (e.g., different sizes, colors).
    """

    product = models.ForeignKey(
        "catalog.Product", on_delete=models.CASCADE, related_name="variants"
    )

    # Variant identification
    sku = models.CharField(
        max_length=100,
        unique=True,
        db_index=True,
        help_text="Unique SKU for this variant",
    )
    name = models.CharField(
        max_length=255, help_text="Variant name (e.g., 'Red - Large', 'Blue - Medium')"
    )

    # Pricing (overrides product base_price if set)
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="Variant price (uses product base_price if not set)",
    )
    compare_at_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="Original price for showing discounts",
    )

    # Inventory
    stock_quantity = models.IntegerField(default=0)

    # Variant attributes (flexible JSON field)
    attributes = models.JSONField(
        default=dict,
        help_text="Variant attributes: {color: 'red', size: 'L', material: 'cotton'}",
    )

    # Physical properties (can override product defaults)
    weight = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="Weight in kilograms (overrides product weight if set)",
    )

    # Status
    is_active = models.BooleanField(default=True)

    # Display order
    order = models.IntegerField(default=0, help_text="Display order among variants")

    class Meta:
        db_table = "product_variants"
        ordering = ["order", "name"]
        verbose_name = "Product Variant"
        verbose_name_plural = "Product Variants"
        indexes = [
            models.Index(fields=["sku"]),
            models.Index(fields=["product", "is_active"]),
        ]

    def __str__(self):
        return f"{self.product.name} - {self.name}"

    def save(self, *args, **kwargs):
        """
        Auto-generate SKU if not provided.
        """
        if not self.sku:
            # Generate variant SKU based on product SKU
            product_sku = self.product.sku if hasattr(self, "product") else "VAR"
            self.sku = f"{product_sku}-{generate_random_string(6)}"

        super().save(*args, **kwargs)

    @property
    def effective_price(self):
        """
        Get the effective price (variant price or product base price).
        """
        return self.price if self.price is not None else self.product.base_price

    @property
    def in_stock(self):
        """
        Check if variant is in stock.
        """
        if not self.product.track_inventory:
            return True
        return self.stock_quantity > 0

    @property
    def display_name(self):
        """
        Get display name combining attributes.
        Example: "Color: Red, Size: Large"
        """
        if not self.attributes:
            return self.name

        parts = [f"{k.title()}: {v}" for k, v in self.attributes.items()]
        return ", ".join(parts)
