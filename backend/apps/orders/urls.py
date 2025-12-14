"""
Orders app URL configuration.
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from apps.orders.views import OrderViewSet

# Create a router and register viewsets
router = DefaultRouter()
router.register(r"", OrderViewSet, basename="order")

app_name = "orders"

urlpatterns = [
    path("", include(router.urls)),
]
