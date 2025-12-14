"""
Django admin configuration for cart app.
"""

from django.contrib import admin
from apps.cart.models import Cart, CartItem


class CartItemInline(admin.TabularInline):
    """
    Inline admin for cart items.
    """

    model = CartItem
    extra = 0
    readonly_fields = ["price_at_addition", "current_price", "total", "created_at"]
    fields = [
        "product",
        "variant",
        "quantity",
        "price_at_addition",
        "current_price",
        "total",
    ]


@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    """
    Admin interface for Cart model.
    """

    list_display = [
        "id",
        "customer",
        "session_key_short",
        "item_count",
        "subtotal",
        "expires_at",
        "created_at",
    ]
    list_filter = ["created_at", "expires_at"]
    search_fields = ["session_key", "customer__email"]
    readonly_fields = ["item_count", "subtotal", "is_expired"]
    inlines = [CartItemInline]

    fieldsets = (
        ("Cart Information", {"fields": ("customer", "session_key", "expires_at")}),
        (
            "Statistics",
            {
                "fields": ("item_count", "subtotal", "is_expired"),
                "classes": ("collapse",),
            },
        ),
        (
            "Timestamps",
            {"fields": ("created_at", "updated_at"), "classes": ("collapse",)},
        ),
    )

    def session_key_short(self, obj):
        """
        Display shortened session key.
        """
        if obj.session_key:
            return f"{obj.session_key[:16]}..."
        return "-"

    session_key_short.short_description = "Session Key"


@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
    """
    Admin interface for CartItem model.
    """

    list_display = [
        "id",
        "cart",
        "product",
        "variant",
        "quantity",
        "price_at_addition",
        "total",
    ]
    list_filter = ["created_at"]
    search_fields = ["product__name", "cart__customer__email", "cart__session_key"]
    readonly_fields = [
        "current_price",
        "total",
        "has_price_changed",
        "created_at",
        "updated_at",
    ]

    fieldsets = (
        (
            "Cart Item Information",
            {"fields": ("cart", "product", "variant", "quantity")},
        ),
        (
            "Pricing",
            {
                "fields": (
                    "price_at_addition",
                    "current_price",
                    "has_price_changed",
                    "total",
                )
            },
        ),
        (
            "Timestamps",
            {"fields": ("created_at", "updated_at"), "classes": ("collapse",)},
        ),
    )
