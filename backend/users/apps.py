"""Configuración de la aplicación de usuarios."""
from django.apps import AppConfig


class UsersConfig(AppConfig):
    """Configuración principal de la app users."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "users"
    verbose_name = "Usuarios y Perfiles de Regalo"

