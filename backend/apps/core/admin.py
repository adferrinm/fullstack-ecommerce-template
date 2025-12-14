"""
Django admin configuration for core app.
"""

from django.contrib import admin
from apps.core.models import SiteConfiguration


@admin.register(SiteConfiguration)
class SiteConfigurationAdmin(admin.ModelAdmin):
    """
    Admin interface for SiteConfiguration.
    """

    list_display = ["site_name", "currency", "contact_email", "updated_at"]
    fieldsets = (
        (
            "Basic Information",
            {"fields": ("site_name", "site_description", "site_url")},
        ),
        ("Contact Information", {"fields": ("contact_email", "contact_phone")}),
        ("Business Settings", {"fields": ("currency", "default_tax_rate")}),
        (
            "E-commerce Settings",
            {"fields": ("allow_guest_checkout", "require_email_verification")},
        ),
        (
            "Advanced Settings",
            {"fields": ("extra_settings",), "classes": ("collapse",)},
        ),
    )

    def has_add_permission(self, request):
        """
        Only allow one SiteConfiguration instance (singleton).
        """
        return not SiteConfiguration.objects.exists()

    def has_delete_permission(self, request, obj=None):
        """
        Prevent deletion of the configuration.
        """
        return False
