"""
Category API views.
"""

from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from django.db.models import Q
from apps.catalog.models import Category
from apps.catalog.serializers import (
    CategoryListSerializer,
    CategoryDetailSerializer,
    CategoryTreeSerializer,
)


class CategoryViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for listing and retrieving categories.

    list: Get all active categories
    retrieve: Get a single category by slug or ID
    tree: Get hierarchical category tree
    """

    queryset = Category.objects.filter(is_active=True)
    permission_classes = [AllowAny]
    lookup_field = "slug"

    def get_serializer_class(self):
        """
        Return appropriate serializer based on action.
        """
        if self.action == "list":
            return CategoryListSerializer
        elif self.action == "tree":
            return CategoryTreeSerializer
        return CategoryDetailSerializer

    def get_queryset(self):
        """
        Optionally filter categories by parent or search.
        """
        queryset = super().get_queryset()

        # Filter by parent
        parent_slug = self.request.query_params.get("parent", None)
        if parent_slug:
            if parent_slug == "root":
                queryset = queryset.filter(parent__isnull=True)
            else:
                queryset = queryset.filter(parent__slug=parent_slug)

        # Search
        search = self.request.query_params.get("search", None)
        if search:
            queryset = queryset.filter(
                Q(name__icontains=search) | Q(description__icontains=search)
            )

        return queryset.order_by("order", "name")

    @action(detail=False, methods=["get"])
    def tree(self, request):
        """
        Get hierarchical category tree (only root categories with children).

        GET /api/v1/categories/tree/
        """
        root_categories = self.get_queryset().filter(parent__isnull=True)
        serializer = CategoryTreeSerializer(root_categories, many=True)
        return Response(serializer.data)
