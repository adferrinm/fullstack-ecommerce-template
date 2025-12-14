"""
Django admin configuration for customers app.
"""

from django.contrib import admin
from apps.customers.models import Customer, Address


class AddressInline(admin.TabularInline):
    """
    Inline admin for customer addresses.
    """

    model = Address
    extra = 0
    fields = [
        "label",
        "full_name",
        "city",
        "country",
        "is_default_shipping",
        "is_default_billing",
    ]
    readonly_fields = ["full_name"]


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    """
    Admin interface for Customer model.
    """

    list_display = ["user", "email", "phone", "accepts_marketing", "created_at"]
    list_filter = ["accepts_marketing", "created_at"]
    search_fields = ["user__email", "user__first_name", "user__last_name", "phone"]
    readonly_fields = ["user", "full_name", "email", "created_at", "updated_at"]
    inlines = [AddressInline]

    fieldsets = (
        ("User Information", {"fields": ("user", "full_name", "email")}),
        ("Contact Information", {"fields": ("phone",)}),
        ("Personal Information", {"fields": ("date_of_birth",)}),
        ("Preferences", {"fields": ("accepts_marketing",)}),
        ("Metadata", {"fields": ("metadata",), "classes": ("collapse",)}),
        (
            "Timestamps",
            {"fields": ("created_at", "updated_at"), "classes": ("collapse",)},
        ),
    )


@admin.register(Address)
class AddressAdmin(admin.ModelAdmin):
    """
    Admin interface for Address model.
    """

    list_display = [
        "customer",
        "label",
        "full_name",
        "city",
        "country",
        "is_default_shipping",
        "is_default_billing",
    ]
    list_filter = ["country", "is_default_shipping", "is_default_billing"]
    search_fields = [
        "customer__user__email",
        "first_name",
        "last_name",
        "city",
        "postal_code",
    ]
    readonly_fields = ["full_name", "created_at", "updated_at"]

    fieldsets = (
        ("Customer", {"fields": ("customer",)}),
        (
            "Address Information",
            {
                "fields": (
                    "label",
                    "first_name",
                    "last_name",
                    "full_name",
                    "company",
                    "phone",
                )
            },
        ),
        (
            "Location",
            {
                "fields": (
                    "address_line_1",
                    "address_line_2",
                    "city",
                    "state",
                    "postal_code",
                    "country",
                )
            },
        ),
        ("Default Flags", {"fields": ("is_default_shipping", "is_default_billing")}),
        (
            "Timestamps",
            {"fields": ("created_at", "updated_at"), "classes": ("collapse",)},
        ),
    )
