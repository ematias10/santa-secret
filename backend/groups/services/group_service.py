"""Servicios de negocio para la creación y administración de grupos de intercambio."""
import uuid
from typing import Any

from django.db import transaction
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework.exceptions import ValidationError

from groups.models import (
    ExchangeGroup,
    ExclusionRule,
    GroupMembership,
    SecretSantaMatch,
)
from users.models import User


def resolve_group_by_invite_code(invite_code: str) -> ExchangeGroup:
    """
    Busca un grupo por su token de invitación completo (UUID) o por los primeros
    8 caracteres del UUID (para soporte de código corto en móvil / Capacitor).
    """
    clean_code = invite_code.strip().lower()
    if "/invite/" in clean_code:
        clean_code = clean_code.split("/invite/")[-1].strip("/").split("?")[0]

    try:
        token_uuid = uuid.UUID(clean_code)
        return get_object_or_404(
            ExchangeGroup.objects.select_related("created_by"),
            invite_token=token_uuid,
        )
    except ValueError:
        if len(clean_code) >= 6:
            matching_groups = list(
                ExchangeGroup.objects.select_related("created_by").filter(
                    invite_token__istartswith=clean_code
                )[:2]
            )
            if len(matching_groups) == 1:
                return matching_groups[0]
        raise ValidationError(
            {"detail": "El código o enlace de invitación no es válido o no existe."}
        )


@transaction.atomic
def create_exchange_group(*, creator: User, group_data: dict[str, Any]) -> ExchangeGroup:
    """Crea un grupo de intercambio y registra automáticamente al creador como ADMIN aprobado."""
    budget_min = int(group_data.get("budget_min", 0))
    budget_max = int(group_data.get("budget_max", 0))
    if budget_max < budget_min:
        raise ValidationError(
            {"budget_max": "El presupuesto máximo debe ser mayor o igual al mínimo."}
        )

    group = ExchangeGroup.objects.create(
        name=group_data["name"].strip(),
        description=group_data.get("description", "").strip(),
        exchange_type=group_data.get(
            "exchange_type", ExchangeGroup.EXCHANGE_TYPE_SECRET_SANTA
        ),
        event_date=group_data["event_date"],
        budget_min=budget_min,
        budget_max=budget_max,
        requires_approval=bool(group_data.get("requires_approval", False)),
        created_by=creator,
    )

    GroupMembership.objects.create(
        group=group,
        user=creator,
        role=GroupMembership.ROLE_ADMIN,
        status=GroupMembership.STATUS_APPROVED,
    )
    return group


@transaction.atomic
def join_group_by_invite_token(
    *, user: User, invite_token: str
) -> tuple[GroupMembership, bool]:
    """Une al usuario al grupo indicado por el token de invitación."""
    group = resolve_group_by_invite_code(invite_token)

    existing_membership = GroupMembership.objects.filter(
        group=group, user=user
    ).first()
    if existing_membership:
        return existing_membership, False

    if group.status != ExchangeGroup.STATUS_OPEN:
        raise ValidationError(
            {
                "detail": (
                    "Este grupo ya cerró el registro o ya realizó el sorteo de Amigo Secreto."
                )
            }
        )

    initial_status = (
        GroupMembership.STATUS_PENDING
        if group.requires_approval
        else GroupMembership.STATUS_APPROVED
    )

    membership = GroupMembership.objects.create(
        group=group,
        user=user,
        role=GroupMembership.ROLE_MEMBER,
        status=initial_status,
    )
    return membership, True


@transaction.atomic
def approve_pending_member(
    *, group: ExchangeGroup, member_public_id: uuid.UUID
) -> GroupMembership:
    """Aprueba a un miembro pendiente dentro de un grupo abierto."""
    membership = get_object_or_404(
        GroupMembership.objects.select_related("user", "group"),
        group=group,
        user__public_id=member_public_id,
    )
    membership.status = GroupMembership.STATUS_APPROVED
    membership.save(update_fields=["status"])
    return membership


@transaction.atomic
def create_exclusion_rule(
    *,
    group: ExchangeGroup,
    giver_public_id: uuid.UUID,
    excluded_receiver_public_id: uuid.UUID,
    bidirectional: bool = True,
) -> list[ExclusionRule]:
    """Crea una regla de exclusión (unidireccional o mutua) entre dos miembros del grupo."""
    if group.status != ExchangeGroup.STATUS_OPEN:
        raise ValidationError(
            {"detail": "Solo se pueden configurar exclusiones antes de realizar el sorteo."}
        )
    if giver_public_id == excluded_receiver_public_id:
        raise ValidationError(
            {"detail": "No es necesario excluir a una persona de sí misma."}
        )

    giver_membership = get_object_or_404(
        GroupMembership.objects.select_related("user"),
        group=group,
        user__public_id=giver_public_id,
        status=GroupMembership.STATUS_APPROVED,
    )
    receiver_membership = get_object_or_404(
        GroupMembership.objects.select_related("user"),
        group=group,
        user__public_id=excluded_receiver_public_id,
        status=GroupMembership.STATUS_APPROVED,
    )

    created_rules: list[ExclusionRule] = []
    rule_forward, _ = ExclusionRule.objects.get_or_create(
        group=group,
        giver=giver_membership.user,
        excluded_receiver=receiver_membership.user,
    )
    created_rules.append(rule_forward)

    if bidirectional:
        rule_backward, _ = ExclusionRule.objects.get_or_create(
            group=group,
            giver=receiver_membership.user,
            excluded_receiver=giver_membership.user,
        )
        created_rules.append(rule_backward)

    return created_rules


@transaction.atomic
def reveal_match_for_giver(*, match: SecretSantaMatch) -> SecretSantaMatch:
    """Marca la tarjeta del Amigo Secreto como revelada por primera vez."""
    if not match.is_revealed_by_giver:
        match.is_revealed_by_giver = True
        match.revealed_at = timezone.now()
        match.save(update_fields=["is_revealed_by_giver", "revealed_at"])
    return match

