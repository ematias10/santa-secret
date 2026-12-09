"""Configuración del panel administrativo con django-unfold para grupos y sorteos."""
from django.contrib import admin
from unfold.admin import ModelAdmin, TabularInline

from groups.models import (
    ExchangeGroup,
    ExclusionRule,
    GroupMembership,
    SecretSantaMatch,
)


class GroupMembershipInline(TabularInline):
    """Inline de membresías dentro de un grupo de intercambio."""

    model = GroupMembership
    extra = 0
    autocomplete_fields = ("user",)


class ExclusionRuleInline(TabularInline):
    """Inline de reglas de exclusión dentro de un grupo de intercambio."""

    model = ExclusionRule
    extra = 0
    autocomplete_fields = ("giver", "excluded_receiver")


@admin.register(ExchangeGroup)
class ExchangeGroupAdmin(ModelAdmin):
    """Administración de grupos de intercambio con django-unfold."""

    list_display = (
        "name",
        "exchange_type",
        "status",
        "event_date",
        "budget_min",
        "budget_max",
        "created_by",
        "created_at",
    )
    list_filter = ("exchange_type", "status", "requires_approval", "event_date")
    search_fields = ("name", "id", "invite_token", "created_by__email")
    readonly_fields = ("id", "invite_token", "created_at")
    inlines = [GroupMembershipInline, ExclusionRuleInline]

    def get_queryset(self, request):
        return super().get_queryset(request).select_related("created_by")


@admin.register(GroupMembership)
class GroupMembershipAdmin(ModelAdmin):
    """Administración y auditoría de membresías de grupo."""

    list_display = ("group", "user", "role", "status", "joined_at")
    list_filter = ("role", "status")
    search_fields = ("group__name", "user__email", "user__first_name")

    def get_queryset(self, request):
        return super().get_queryset(request).select_related("group", "user")


@admin.register(ExclusionRule)
class ExclusionRuleAdmin(ModelAdmin):
    """Administración de restricciones de sorteo."""

    list_display = ("group", "giver", "excluded_receiver")
    list_filter = ("group",)
    search_fields = ("group__name", "giver__email", "excluded_receiver__email")

    def get_queryset(self, request):
        return (
            super()
            .get_queryset(request)
            .select_related("group", "giver", "excluded_receiver")
        )


@admin.register(SecretSantaMatch)
class SecretSantaMatchAdmin(ModelAdmin):
    """Auditoría de emparejamientos generados por el sorteo (sin revelar destinatario en listado general)."""

    list_display = ("group", "giver", "is_revealed_by_giver", "revealed_at")
    list_filter = ("is_revealed_by_giver", "group")
    search_fields = ("group__name", "giver__email")
    readonly_fields = ("group", "giver", "receiver", "revealed_at")

    def get_queryset(self, request):
        return (
            super()
            .get_queryset(request)
            .select_related("group", "giver", "receiver")
        )

