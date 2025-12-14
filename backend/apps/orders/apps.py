"""
Orders app configuration.
"""

from django.apps import AppConfig


class OrdersConfig(AppConfig):
    """
    Configuration for the orders app.
    Manages customer orders and order processing.
    """

    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.orders"
    verbose_name = "Orders"

    def ready(self):
        """
        Import signals and perform other initialization tasks.
        """
        # Import signals here when we create them
        pass
