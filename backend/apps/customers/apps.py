"""
Customers app configuration.
"""

from django.apps import AppConfig


class CustomersConfig(AppConfig):
    """
    Configuration for the customers app.
    Manages customer profiles, authentication, and addresses.
    """

    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.customers"
    verbose_name = "Customers"

    def ready(self):
        """
        Import signals and perform other initialization tasks.
        """
        import apps.customers.signals  # noqa
