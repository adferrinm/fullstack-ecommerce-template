"""
API v1 URL configuration.
Aggregates all app URLs under /api/v1/
"""

from django.urls import path, include

app_name = "api_v1"

urlpatterns = [
    # Catalog endpoints
    path("catalog/", include("apps.catalog.urls", namespace="catalog")),
    # Cart endpoints
    path("cart/", include("apps.cart.urls", namespace="cart")),
    # Orders endpoints
    path("orders/", include("apps.orders.urls", namespace="orders")),
    # Customers endpoints (auth, profile, addresses)
    path("customers/", include("apps.customers.urls", namespace="customers")),
]
