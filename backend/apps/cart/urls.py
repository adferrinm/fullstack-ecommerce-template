"""
Cart app URL configuration.
"""

from django.urls import path
from apps.cart.views import CartViewSet

app_name = "cart"

urlpatterns = [
    # Cart endpoints
    path("", CartViewSet.as_view({"get": "retrieve"}), name="cart-detail"),
    path("add_item/", CartViewSet.as_view({"post": "add_item"}), name="cart-add-item"),
    path(
        "update_item/<uuid:item_id>/",
        CartViewSet.as_view({"patch": "update_item"}),
        name="cart-update-item",
    ),
    path(
        "remove_item/<uuid:item_id>/",
        CartViewSet.as_view({"delete": "remove_item"}),
        name="cart-remove-item",
    ),
    path("clear/", CartViewSet.as_view({"delete": "clear"}), name="cart-clear"),
]
