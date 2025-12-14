"""
Cart serializers for the API.
"""

from rest_framework import serializers
from apps.cart.models import Cart, CartItem
from apps.catalog.serializers import ProductListSerializer, ProductVariantListSerializer


class CartItemSerializer(serializers.ModelSerializer):
    """
    Serializer for cart items.
    """

    product = ProductListSerializer(read_only=True)
    variant = ProductVariantListSerializer(read_only=True)
    total = serializers.ReadOnlyField()
    current_price = serializers.ReadOnlyField()
    has_price_changed = serializers.ReadOnlyField()

    class Meta:
        model = CartItem
        fields = [
            "id",
            "product",
            "variant",
            "quantity",
            "price_at_addition",
            "current_price",
            "has_price_changed",
            "total",
            "created_at",
        ]


class CartSerializer(serializers.ModelSerializer):
    """
    Serializer for shopping cart.
    """

    items = CartItemSerializer(many=True, read_only=True)
    item_count = serializers.ReadOnlyField()
    subtotal = serializers.ReadOnlyField()
    totals = serializers.SerializerMethodField()

    class Meta:
        model = Cart
        fields = [
            "id",
            "items",
            "item_count",
            "subtotal",
            "totals",
            "expires_at",
            "created_at",
            "updated_at",
        ]

    def get_totals(self, obj):
        """
        Get calculated totals for the cart.
        """
        from apps.cart.services.cart_service import CartService

        return CartService.calculate_totals(obj)


class AddToCartSerializer(serializers.Serializer):
    """
    Serializer for adding items to cart.
    """

    product_id = serializers.UUIDField(required=True)
    variant_id = serializers.UUIDField(required=False, allow_null=True)
    quantity = serializers.IntegerField(required=False, default=1, min_value=1)


class UpdateCartItemSerializer(serializers.Serializer):
    """
    Serializer for updating cart item quantity.
    """

    quantity = serializers.IntegerField(required=True, min_value=0)
