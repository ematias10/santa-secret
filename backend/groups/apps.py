"""Configuración de la aplicación de grupos de intercambio."""
from django.apps import AppConfig


class GroupsConfig(AppConfig):
    """Configuración principal de la app groups."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "groups"
    verbose_name = "Grupos de Intercambio y Sorteos"

