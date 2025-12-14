"""
Product media models (images, videos, etc.).
"""

from django.db import models
from apps.core.models import TimestampedModel


class ProductImage(TimestampedModel):
    """
    Product image model.
    Each product can have multiple images.
    """

    product = models.ForeignKey(
        "catalog.Product", on_delete=models.CASCADE, related_name="images"
    )

    variant = models.ForeignKey(
        "catalog.ProductVariant",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="images",
        help_text="Link image to specific variant (optional)",
    )

    # Image file
    image = models.ImageField(upload_to="products/", help_text="Product image")

    # Image metadata
    alt_text = models.CharField(
        max_length=255, blank=True, help_text="Alt text for SEO and accessibility"
    )

    # Display settings
    is_primary = models.BooleanField(
        default=False, help_text="Primary image shown in listings"
    )
    order = models.IntegerField(default=0, help_text="Display order in image gallery")

    class Meta:
        db_table = "product_images"
        ordering = ["order", "created_at"]
        verbose_name = "Product Image"
        verbose_name_plural = "Product Images"
        indexes = [
            models.Index(fields=["product", "order"]),
            models.Index(fields=["product", "is_primary"]),
        ]

    def __str__(self):
        return f"Image for {self.product.name}"

    def save(self, *args, **kwargs):
        """
        Auto-generate alt_text if not provided.
        Ensure only one primary image per product.
        """
        if not self.alt_text and self.product:
            self.alt_text = self.product.name

        # If setting this as primary, unset other primary images
        if self.is_primary:
            ProductImage.objects.filter(product=self.product, is_primary=True).exclude(
                id=self.id
            ).update(is_primary=False)

        super().save(*args, **kwargs)
