"""
Category serializers for the API.
"""

from rest_framework import serializers
from apps.catalog.models import Category


class CategoryListSerializer(serializers.ModelSerializer):
    """
    Serializer for listing categories (minimal fields).
    """

    product_count = serializers.SerializerMethodField()

    class Meta:
        model = Category
        fields = [
            "id",
            "name",
            "slug",
            "image",
            "is_active",
            "product_count",
        ]

    def get_product_count(self, obj):
        """
        Get the count of active products in this category.
        """
        return obj.products.filter(is_active=True).count()


class CategoryDetailSerializer(serializers.ModelSerializer):
    """
    Serializer for category detail view (all fields).
    """

    parent = CategoryListSerializer(read_only=True)
    children = CategoryListSerializer(many=True, read_only=True)
    full_path = serializers.ReadOnlyField()
    product_count = serializers.SerializerMethodField()

    class Meta:
        model = Category
        fields = [
            "id",
            "name",
            "slug",
            "description",
            "parent",
            "children",
            "image",
            "is_active",
            "order",
            "meta_title",
            "meta_description",
            "full_path",
            "product_count",
            "created_at",
            "updated_at",
        ]

    def get_product_count(self, obj):
        """
        Get the count of active products in this category.
        """
        return obj.products.filter(is_active=True).count()


class CategoryTreeSerializer(serializers.ModelSerializer):
    """
    Serializer for category tree (recursive structure).
    """

    children = serializers.SerializerMethodField()

    class Meta:
        model = Category
        fields = [
            "id",
            "name",
            "slug",
            "image",
            "is_active",
            "order",
            "children",
        ]

    def get_children(self, obj):
        """
        Recursively serialize children categories.
        """
        children = obj.children.filter(is_active=True).order_by("order", "name")
        return CategoryTreeSerializer(children, many=True).data
