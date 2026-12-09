"""Configuración del panel administrativo con django-unfold para el modelo User."""
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from unfold.admin import ModelAdmin

from users.models import User


@admin.register(User)
class UserAdmin(BaseUserAdmin, ModelAdmin):
    """Administración moderna de usuarios y auditoría de fichas de regalo."""

    list_display = (
        "email",
        "phone",
        "first_name",
        "public_id",
        "is_profile_complete",
        "is_staff",
        "date_joined",
    )
    list_filter = ("is_profile_complete", "is_staff", "is_superuser", "is_active")
    search_fields = ("email", "phone", "first_name", "last_name", "public_id")
    ordering = ("-date_joined",)
    readonly_fields = ("public_id", "is_profile_complete", "date_joined", "last_login")

    fieldsets = (
        (
            "Identificación y Credenciales",
            {"fields": ("public_id", "email", "phone", "is_managed_member", "username", "password", "avatar_seed")},
        ),
        (
            "Información Personal",
            {"fields": ("first_name", "last_name")},
        ),
        (
            "Ficha de Regalo y Tallas",
            {
                "fields": (
                    "is_profile_complete",
                    "shirt_size",
                    "pants_size",
                    "shoe_size",
                    "favorite_colors",
                    "interests_and_hobbies",
                    "dislikes_and_allergies",
                    "wishlist_notes",
                )
            },
        ),
        (
            "Permisos y Estado",
            {
                "fields": (
                    "is_active",
                    "is_staff",
                    "is_superuser",
                    "groups",
                    "user_permissions",
                )
            },
        ),
        ("Fechas Importantes", {"fields": ("last_login", "date_joined")}),
    )
    add_fieldsets = (
        (
            None,
            {
                "classes": ("wide",),
                "fields": ("email", "first_name", "password1", "password2"),
            },
        ),
    )

