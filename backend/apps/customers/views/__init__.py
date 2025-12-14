"""
Customers views exports.
"""

from .auth import (
    RegisterView,
    LoginView,
    LogoutView,
    ChangePasswordView,
    MeView,
)
from .customer import CustomerViewSet
from .address import AddressViewSet

__all__ = [
    "RegisterView",
    "LoginView",
    "LogoutView",
    "ChangePasswordView",
    "MeView",
    "CustomerViewSet",
    "AddressViewSet",
]
