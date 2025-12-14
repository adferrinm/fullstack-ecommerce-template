"""
Product API views.
"""

from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from django.db.models import Q
from apps.catalog.models import Product
from apps.catalog.serializers import (
    ProductListSerializer,
    ProductDetailSerializer,
)


class ProductViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for listing and retrieving products.

    list: Get all active products with filtering and search
    retrieve: Get a single product by slug or ID
    featured: Get featured products
    """

    queryset = (
        Product.objects.filter(is_active=True)
        .select_related("category")
        .prefetch_related("images", "variants")
    )
    permission_classes = [AllowAny]
    lookup_field = "slug"

    def get_serializer_class(self):
        """
        Return appropriate serializer based on action.
        """
        if self.action == "list" or self.action == "featured":
            return ProductListSerializer
        return ProductDetailSerializer

    def get_queryset(self):
        """
        Filter products by category, price range, search, etc.
        """
        queryset = super().get_queryset()

        # Filter by category
        category_slug = self.request.query_params.get("category", None)
        if category_slug:
            queryset = queryset.filter(category__slug=category_slug)

        # Filter by featured
        featured = self.request.query_params.get("featured", None)
        if featured and featured.lower() == "true":
            queryset = queryset.filter(is_featured=True)

        # Filter by price range
        min_price = self.request.query_params.get("min_price", None)
        max_price = self.request.query_params.get("max_price", None)
        if min_price:
            queryset = queryset.filter(base_price__gte=min_price)
        if max_price:
            queryset = queryset.filter(base_price__lte=max_price)

        # Filter by in stock
        in_stock = self.request.query_params.get("in_stock", None)
        if in_stock and in_stock.lower() == "true":
            queryset = queryset.filter(
                Q(track_inventory=False) | Q(stock_quantity__gt=0)
            )

        # Search
        search = self.request.query_params.get("search", None)
        if search:
            queryset = queryset.filter(
                Q(name__icontains=search)
                | Q(description__icontains=search)
                | Q(short_description__icontains=search)
                | Q(sku__icontains=search)
            )

        # Ordering
        ordering = self.request.query_params.get("ordering", "-created_at")
        queryset = queryset.order_by(ordering)

        return queryset

    @action(detail=False, methods=["get"])
    def featured(self, request):
        """
        Get featured products.

        GET /api/v1/products/featured/
        """
        featured_products = self.get_queryset().filter(is_featured=True)[:12]
        serializer = self.get_serializer(featured_products, many=True)
        return Response(serializer.data)
