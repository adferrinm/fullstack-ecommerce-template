"""
Cart app configuration.
"""

from django.apps import AppConfig


class CartConfig(AppConfig):
    """
    Configuration for the cart app.
    Manages shopping cart functionality.
    """

    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.cart"
    verbose_name = "Cart"

    def ready(self):
        """
        Import signals and perform other initialization tasks.
        """
        # Import signals here when we create them
        pass
