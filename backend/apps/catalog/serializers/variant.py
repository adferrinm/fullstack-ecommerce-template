"""
Product variant serializers for the API.
"""

from rest_framework import serializers
from apps.catalog.models import ProductVariant, ProductImage


class ProductVariantImageSerializer(serializers.ModelSerializer):
    """
    Serializer for variant images.
    """

    class Meta:
        model = ProductImage
        fields = ["id", "image", "alt_text"]


class ProductVariantListSerializer(serializers.ModelSerializer):
    """
    Serializer for listing product variants (minimal fields).
    """

    effective_price = serializers.ReadOnlyField()
    in_stock = serializers.ReadOnlyField()
    display_name = serializers.ReadOnlyField()
    images = ProductVariantImageSerializer(many=True, read_only=True)

    class Meta:
        model = ProductVariant
        fields = [
            "id",
            "sku",
            "name",
            "display_name",
            "price",
            "effective_price",
            "compare_at_price",
            "stock_quantity",
            "in_stock",
            "attributes",
            "is_active",
            "images",
        ]


class ProductVariantDetailSerializer(serializers.ModelSerializer):
    """
    Serializer for product variant detail view (all fields).
    """

    effective_price = serializers.ReadOnlyField()
    in_stock = serializers.ReadOnlyField()
    display_name = serializers.ReadOnlyField()
    images = ProductVariantImageSerializer(many=True, read_only=True)

    class Meta:
        model = ProductVariant
        fields = [
            "id",
            "product",
            "sku",
            "name",
            "display_name",
            "price",
            "effective_price",
            "compare_at_price",
            "stock_quantity",
            "in_stock",
            "attributes",
            "weight",
            "is_active",
            "order",
            "images",
            "created_at",
            "updated_at",
        ]
