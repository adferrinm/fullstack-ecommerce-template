"""
Product model - the core of the catalog.
"""

from django.db import models
from decimal import Decimal
from apps.core.models import TimestampedModel
from apps.core.utils.slug import generate_unique_slug, generate_random_string


class Product(TimestampedModel):
    """
    Main product model.
    Represents a product in the catalog (can have multiple variants).
    """

    # Basic information
    name = models.CharField(max_length=255)
    slug = models.SlugField(max_length=255, unique=True, db_index=True)
    sku = models.CharField(
        max_length=100,
        unique=True,
        db_index=True,
        help_text="Stock Keeping Unit - unique product identifier",
    )

    # Category relationship
    category = models.ForeignKey(
        "catalog.Category",
        on_delete=models.SET_NULL,
        null=True,
        related_name="products",
    )

    # Descriptions
    short_description = models.TextField(
        max_length=500,
        blank=True,
        help_text="Brief description for product cards and listings",
    )
    description = models.TextField(
        blank=True, help_text="Full product description (supports HTML)"
    )

    # Pricing
    base_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        help_text="Base price (variants can override this)",
    )
    compare_at_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="Original price for showing discounts",
    )
    cost_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="Cost of goods (for profit calculations)",
    )

    # Inventory (for simple products without variants)
    stock_quantity = models.IntegerField(
        default=0, help_text="Stock quantity (only used if product has no variants)"
    )
    track_inventory = models.BooleanField(
        default=True, help_text="Whether to track inventory for this product"
    )
    allow_backorder = models.BooleanField(
        default=False, help_text="Allow orders when out of stock"
    )

    # Physical properties (for shipping calculations)
    weight = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="Weight in kilograms",
    )
    dimensions = models.JSONField(
        default=dict,
        blank=True,
        help_text="Dimensions in cm: {width: 10, height: 20, depth: 5}",
    )

    # Status and visibility
    is_active = models.BooleanField(default=True)
    is_featured = models.BooleanField(
        default=False, help_text="Show in featured products section"
    )

    # SEO fields
    meta_title = models.CharField(max_length=255, blank=True)
    meta_description = models.TextField(blank=True)

    # Additional data
    extra_data = models.JSONField(
        default=dict, blank=True, help_text="Additional custom attributes"
    )

    class Meta:
        db_table = "products"
        ordering = ["-created_at"]
        verbose_name = "Product"
        verbose_name_plural = "Products"
        indexes = [
            models.Index(fields=["slug"]),
            models.Index(fields=["sku"]),
            models.Index(fields=["is_active", "-created_at"]),
            models.Index(fields=["category", "is_active"]),
        ]

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        """
        Auto-generate slug and SKU if not provided.
        """
        if not self.slug:
            self.slug = generate_unique_slug(Product, self.name)

        if not self.sku:
            # Generate SKU: PROD-XXXXXXXX
            self.sku = f"PROD-{generate_random_string(8)}"

        super().save(*args, **kwargs)

    @property
    def has_variants(self):
        """
        Check if product has variants.
        """
        return self.variants.exists()

    @property
    def in_stock(self):
        """
        Check if product is in stock.
        """
        if not self.track_inventory:
            return True

        if self.has_variants:
            return self.variants.filter(stock_quantity__gt=0, is_active=True).exists()

        return self.stock_quantity > 0

    @property
    def price(self):
        """
        Get the effective price (lowest variant price or base price).
        """
        if self.has_variants:
            variant_prices = self.variants.filter(is_active=True).values_list(
                "price", flat=True
            )
            if variant_prices:
                return min(variant_prices)

        return self.base_price

    @property
    def discount_percentage(self):
        """
        Calculate discount percentage if compare_at_price is set.
        """
        if self.compare_at_price and self.compare_at_price > self.price:
            discount = (
                (self.compare_at_price - self.price) / self.compare_at_price
            ) * 100
            return round(discount, 2)
        return Decimal("0.00")

    def get_primary_image(self):
        """
        Get the primary product image.
        """
        return self.images.filter(is_primary=True).first() or self.images.first()
