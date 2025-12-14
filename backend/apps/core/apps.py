"""
Core app configuration.
"""

from django.apps import AppConfig


class CoreConfig(AppConfig):
    """
    Configuration for the core app.
    Contains base models and utilities used across the platform.
    """

    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.core"
    verbose_name = "Core"

    def ready(self):
        """
        Import signals and perform other initialization tasks.
        """
        # Import signals here when we create them
        pass
