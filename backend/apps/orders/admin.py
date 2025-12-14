"""
Django admin configuration for orders app.
"""

from django.contrib import admin
from apps.orders.models import Order, OrderItem


class OrderItemInline(admin.TabularInline):
    """
    Inline admin for order items.
    """

    model = OrderItem
    extra = 0
    readonly_fields = [
        "product",
        "variant",
        "quantity",
        "unit_price",
        "subtotal",
        "display_name",
    ]
    fields = ["display_name", "quantity", "unit_price", "subtotal"]
    can_delete = False


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    """
    Admin interface for Order model.
    """

    list_display = [
        "order_number",
        "customer",
        "status",
        "payment_status",
        "total",
        "item_count",
        "placed_at",
    ]
    list_filter = ["status", "payment_status", "placed_at", "paid_at"]
    search_fields = ["order_number", "customer__email", "payment_transaction_id"]
    readonly_fields = [
        "order_number",
        "item_count",
        "placed_at",
        "paid_at",
        "shipped_at",
        "delivered_at",
        "created_at",
        "updated_at",
    ]
    inlines = [OrderItemInline]

    fieldsets = (
        (
            "Order Information",
            {"fields": ("order_number", "customer", "status", "payment_status")},
        ),
        (
            "Pricing",
            {"fields": ("subtotal", "tax", "shipping_cost", "discount", "total")},
        ),
        (
            "Addresses",
            {
                "fields": ("shipping_address", "billing_address"),
                "classes": ("collapse",),
            },
        ),
        ("Payment", {"fields": ("payment_method", "payment_transaction_id")}),
        ("Notes", {"fields": ("notes", "admin_notes"), "classes": ("collapse",)}),
        (
            "Timestamps",
            {
                "fields": (
                    "placed_at",
                    "paid_at",
                    "shipped_at",
                    "delivered_at",
                    "created_at",
                    "updated_at",
                ),
                "classes": ("collapse",),
            },
        ),
    )

    def item_count(self, obj):
        """
        Display item count.
        """
        return obj.item_count

    item_count.short_description = "Items"


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    """
    Admin interface for OrderItem model.
    """

    list_display = ["id", "order", "display_name", "quantity", "unit_price", "subtotal"]
    list_filter = ["created_at"]
    search_fields = ["order__order_number", "product__name"]
    readonly_fields = ["display_name", "subtotal", "created_at", "updated_at"]

    fieldsets = (
        (
            "Order Item Information",
            {"fields": ("order", "product", "variant", "quantity")},
        ),
        ("Pricing", {"fields": ("unit_price", "subtotal")}),
        (
            "Product Snapshot",
            {"fields": ("product_snapshot",), "classes": ("collapse",)},
        ),
        (
            "Timestamps",
            {"fields": ("created_at", "updated_at"), "classes": ("collapse",)},
        ),
    )
