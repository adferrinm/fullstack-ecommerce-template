"""
Catalog app configuration.
"""

from django.apps import AppConfig


class CatalogConfig(AppConfig):
    """
    Configuration for the catalog app.
    Manages products, categories, and variants.
    """

    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.catalog"
    verbose_name = "Catalog"

    def ready(self):
        """
        Import signals and perform other initialization tasks.
        """
        # Import signals here when we create them
        pass
