"""
Product serializers for the API.
"""

from rest_framework import serializers
from apps.catalog.models import Product, ProductImage
from apps.catalog.serializers.category import CategoryListSerializer
from apps.catalog.serializers.variant import ProductVariantListSerializer


class ProductImageSerializer(serializers.ModelSerializer):
    """
    Serializer for product images.
    """

    class Meta:
        model = ProductImage
        fields = [
            "id",
            "image",
            "alt_text",
            "is_primary",
            "order",
        ]


class ProductListSerializer(serializers.ModelSerializer):
    """
    Serializer for listing products (minimal fields for performance).
    """

    category = CategoryListSerializer(read_only=True)
    primary_image = serializers.SerializerMethodField()
    price = serializers.ReadOnlyField()
    in_stock = serializers.ReadOnlyField()
    discount_percentage = serializers.ReadOnlyField()

    class Meta:
        model = Product
        fields = [
            "id",
            "name",
            "slug",
            "sku",
            "category",
            "short_description",
            "price",
            "base_price",
            "compare_at_price",
            "discount_percentage",
            "in_stock",
            "is_featured",
            "primary_image",
        ]

    def get_primary_image(self, obj):
        """
        Get the primary product image.
        """
        primary_image = obj.get_primary_image()
        if primary_image:
            return ProductImageSerializer(primary_image).data
        return None


class ProductDetailSerializer(serializers.ModelSerializer):
    """
    Serializer for product detail view (all fields including variants and images).
    """

    category = CategoryListSerializer(read_only=True)
    images = ProductImageSerializer(many=True, read_only=True)
    variants = ProductVariantListSerializer(many=True, read_only=True)
    price = serializers.ReadOnlyField()
    in_stock = serializers.ReadOnlyField()
    has_variants = serializers.ReadOnlyField()
    discount_percentage = serializers.ReadOnlyField()

    class Meta:
        model = Product
        fields = [
            "id",
            "name",
            "slug",
            "sku",
            "category",
            "short_description",
            "description",
            "base_price",
            "price",
            "compare_at_price",
            "discount_percentage",
            "stock_quantity",
            "track_inventory",
            "allow_backorder",
            "in_stock",
            "has_variants",
            "weight",
            "dimensions",
            "is_active",
            "is_featured",
            "meta_title",
            "meta_description",
            "extra_data",
            "images",
            "variants",
            "created_at",
            "updated_at",
        ]
