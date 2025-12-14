"""
Cart item model.
"""

from django.db import models
from decimal import Decimal
from apps.core.models import TimestampedModel
from apps.core.exceptions import InsufficientStockException


class CartItem(TimestampedModel):
    """
    Individual item in a shopping cart.
    Stores a snapshot of the price at the time of addition.
    """

    cart = models.ForeignKey(
        "cart.Cart", on_delete=models.CASCADE, related_name="items"
    )

    product = models.ForeignKey(
        "catalog.Product", on_delete=models.CASCADE, related_name="cart_items"
    )

    variant = models.ForeignKey(
        "catalog.ProductVariant",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="cart_items",
        help_text="Product variant (if applicable)",
    )

    quantity = models.PositiveIntegerField(default=1)

    # Price snapshot (at time of addition to cart)
    price_at_addition = models.DecimalField(
        max_digits=10, decimal_places=2, help_text="Price when item was added to cart"
    )

    class Meta:
        db_table = "cart_items"
        ordering = ["created_at"]
        verbose_name = "Cart Item"
        verbose_name_plural = "Cart Items"
        unique_together = [["cart", "product", "variant"]]
        indexes = [
            models.Index(fields=["cart", "product"]),
        ]

    def __str__(self):
        if self.variant:
            return f"{self.product.name} - {self.variant.name} x{self.quantity}"
        return f"{self.product.name} x{self.quantity}"

    def save(self, *args, **kwargs):
        """
        Auto-set price snapshot if not provided.
        Validate stock availability before saving.
        """
        # Set price snapshot
        if not self.price_at_addition:
            if self.variant:
                self.price_at_addition = self.variant.effective_price
            else:
                self.price_at_addition = self.product.base_price

        # Validate stock
        self.validate_stock()

        super().save(*args, **kwargs)

        # Refresh cart expiration on item update
        self.cart.refresh_expiration()

    def validate_stock(self):
        """
        Validate that requested quantity is available in stock.
        Raises InsufficientStockException if not enough stock.
        """
        # Get available stock
        if self.variant:
            available_stock = self.variant.stock_quantity
            track_inventory = self.product.track_inventory
            allow_backorder = self.product.allow_backorder
        else:
            available_stock = self.product.stock_quantity
            track_inventory = self.product.track_inventory
            allow_backorder = self.product.allow_backorder

        # Skip validation if not tracking inventory or backorders allowed
        if not track_inventory or allow_backorder:
            return

        # Check stock
        if self.quantity > available_stock:
            raise InsufficientStockException(
                f"Only {available_stock} units available in stock"
            )

    @property
    def current_price(self):
        """
        Get current price (may differ from price_at_addition).
        """
        if self.variant:
            return self.variant.effective_price
        return self.product.base_price

    @property
    def total(self):
        """
        Calculate total price for this cart item (quantity * price_at_addition).
        """
        return self.price_at_addition * self.quantity

    @property
    def has_price_changed(self):
        """
        Check if current price differs from price at addition.
        """
        return self.current_price != self.price_at_addition
