"""
Order serializers for the API.
"""

from rest_framework import serializers
from apps.orders.models import Order, OrderItem
from apps.catalog.serializers import ProductListSerializer, ProductVariantListSerializer


class OrderItemSerializer(serializers.ModelSerializer):
    """
    Serializer for order items.
    """

    product = ProductListSerializer(read_only=True)
    variant = ProductVariantListSerializer(read_only=True)
    display_name = serializers.ReadOnlyField()

    class Meta:
        model = OrderItem
        fields = [
            "id",
            "product",
            "variant",
            "quantity",
            "unit_price",
            "subtotal",
            "product_snapshot",
            "display_name",
        ]


class OrderListSerializer(serializers.ModelSerializer):
    """
    Serializer for listing orders (minimal fields).
    """

    item_count = serializers.ReadOnlyField()

    class Meta:
        model = Order
        fields = [
            "id",
            "order_number",
            "status",
            "payment_status",
            "total",
            "item_count",
            "placed_at",
        ]


class OrderDetailSerializer(serializers.ModelSerializer):
    """
    Serializer for order detail view (all fields).
    """

    items = OrderItemSerializer(many=True, read_only=True)
    item_count = serializers.ReadOnlyField()
    can_cancel = serializers.ReadOnlyField()
    can_refund = serializers.ReadOnlyField()

    class Meta:
        model = Order
        fields = [
            "id",
            "order_number",
            "status",
            "payment_status",
            "subtotal",
            "tax",
            "shipping_cost",
            "discount",
            "total",
            "shipping_address",
            "billing_address",
            "payment_method",
            "payment_transaction_id",
            "notes",
            "items",
            "item_count",
            "can_cancel",
            "can_refund",
            "placed_at",
            "paid_at",
            "shipped_at",
            "delivered_at",
            "created_at",
            "updated_at",
        ]


class CreateOrderSerializer(serializers.Serializer):
    """
    Serializer for creating an order from cart.
    """

    shipping_address = serializers.JSONField(required=True)
    billing_address = serializers.JSONField(required=True)
    payment_method = serializers.CharField(required=False, default="pending")
    notes = serializers.CharField(required=False, allow_blank=True)

    def validate_shipping_address(self, value):
        """
        Validate shipping address has required fields.
        """
        required_fields = [
            "first_name",
            "last_name",
            "address_line_1",
            "city",
            "postal_code",
            "country",
        ]
        for field in required_fields:
            if field not in value:
                raise serializers.ValidationError(f"Missing required field: {field}")
        return value

    def validate_billing_address(self, value):
        """
        Validate billing address has required fields.
        """
        required_fields = [
            "first_name",
            "last_name",
            "address_line_1",
            "city",
            "postal_code",
            "country",
        ]
        for field in required_fields:
            if field not in value:
                raise serializers.ValidationError(f"Missing required field: {field}")
        return value


class CancelOrderSerializer(serializers.Serializer):
    """
    Serializer for cancelling an order.
    """

    reason = serializers.CharField(required=False, allow_blank=True)
