"""
Catalog app URL configuration.
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from apps.catalog.views import CategoryViewSet, ProductViewSet

# Create a router and register viewsets
router = DefaultRouter()
router.register(r"categories", CategoryViewSet, basename="category")
router.register(r"products", ProductViewSet, basename="product")

app_name = "catalog"

urlpatterns = [
    path("", include(router.urls)),
]
