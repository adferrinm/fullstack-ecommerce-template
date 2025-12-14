"""
Customers app URL configuration.
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from apps.customers.views import (
    RegisterView,
    LoginView,
    LogoutView,
    ChangePasswordView,
    MeView,
    CustomerViewSet,
    AddressViewSet,
)

# Create a router for viewsets
router = DefaultRouter()
router.register(r"addresses", AddressViewSet, basename="address")

app_name = "customers"

urlpatterns = [
    # Authentication endpoints
    path("auth/register/", RegisterView.as_view(), name="register"),
    path("auth/login/", LoginView.as_view(), name="login"),
    path("auth/logout/", LogoutView.as_view(), name="logout"),
    path("auth/change-password/", ChangePasswordView.as_view(), name="change-password"),
    path("auth/me/", MeView.as_view(), name="me"),
    # Customer profile endpoints
    path(
        "profile/",
        CustomerViewSet.as_view(
            {"get": "retrieve", "put": "update", "patch": "partial_update"}
        ),
        name="profile",
    ),
    # Address endpoints (from router)
    path("", include(router.urls)),
]
