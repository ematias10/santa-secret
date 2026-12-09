"""Selectores de base de datos con tolerancia cero al problema N+1 y protección IDOR."""
import uuid
from typing import Any

from django.db.models import Count, Prefetch, Q, QuerySet
from rest_framework.exceptions import NotFound, PermissionDenied

from groups.models import (
    ExchangeGroup,
    ExclusionRule,
    GroupMembership,
    SecretSantaMatch,
)
from groups.services.group_service import resolve_group_by_invite_code
from users.models import User


def get_user_groups_queryset(*, user: User) -> QuerySet[ExchangeGroup]:
    """
    Devuelve los grupos donde el usuario tiene membresía (aprobada o pendiente),
    optimizando relaciones con `select_related` y `prefetch_related`.
    """
    memberships_prefetch = Prefetch(
        "memberships",
        queryset=GroupMembership.objects.select_related("user").order_by("joined_at"),
    )
    return (
        ExchangeGroup.objects.filter(memberships__user=user)
        .select_related("created_by")
        .prefetch_related(memberships_prefetch)
        .annotate(
            approved_member_count=Count(
                "memberships",
                filter=Q(memberships__status=GroupMembership.STATUS_APPROVED),
                distinct=True,
            )
        )
        .order_by("-created_at")
        .distinct()
    )


def get_group_for_approved_member(*, group_id: uuid.UUID, user: User) -> ExchangeGroup:
    """
    Obtiene un grupo verificando en la capa de base de datos que `user` sea un miembro
    con estado `APPROVED`. Si no pertenece o está pendiente, lanza 404 (protección IDOR).
    """
    memberships_prefetch = Prefetch(
        "memberships",
        queryset=GroupMembership.objects.select_related("user").order_by("joined_at"),
    )
    exclusions_prefetch = Prefetch(
        "exclusions",
        queryset=ExclusionRule.objects.select_related("giver", "excluded_receiver"),
    )

    group = (
        ExchangeGroup.objects.filter(
            id=group_id,
            memberships__user=user,
            memberships__status=GroupMembership.STATUS_APPROVED,
        )
        .select_related("created_by")
        .prefetch_related(memberships_prefetch, exclusions_prefetch)
        .first()
    )
    if not group:
        raise NotFound("No se encontró el grupo o no tienes permiso para acceder a él.")
    return group


def get_public_invite_preview(*, invite_token: str) -> dict[str, Any]:
    """
    Devuelve únicamente la vista previa mínima de una invitación pública.
    Jamás expone la lista de miembros ni sus fichas de regalo.
    """
    group = resolve_group_by_invite_code(invite_token)
    member_count = GroupMembership.objects.filter(
        group=group,
        status=GroupMembership.STATUS_APPROVED,
    ).count()
    creator_name = (
        group.created_by.first_name.strip()
        or (group.created_by.email or "").split("@")[0]
    )
    return {
        "group_name": group.name,
        "description": group.description,
        "created_by_name": creator_name,
        "event_date": group.event_date,
        "member_count": member_count,
        "budget_min": group.budget_min,
        "budget_max": group.budget_max,
        "exchange_type": group.exchange_type,
        "status": group.status,
        "requires_approval": group.requires_approval,
        "invite_token": str(group.invite_token),
    }


def get_my_secret_santa_match(*, group: ExchangeGroup, user: User) -> SecretSantaMatch:
    """
    Obtiene el emparejamiento del usuario autenticado dentro de un grupo `SECRET_SANTA`
    con estado `DRAWN`, usando `select_related('receiver', 'group')`.
    """
    if group.exchange_type != ExchangeGroup.EXCHANGE_TYPE_SECRET_SANTA:
        raise PermissionDenied(
            "Este grupo es de tipo Regalos para Todos y no tiene sorteo individual."
        )
    if group.status != ExchangeGroup.STATUS_DRAWN:
        raise NotFound("El sorteo de Amigo Secreto aún no se ha realizado en este grupo.")

    match = (
        SecretSantaMatch.objects.select_related("receiver", "group")
        .filter(group=group, giver=user)
        .first()
    )
    if not match:
        raise NotFound("No tienes una asignación registrada en este sorteo.")
    return match


def get_authorized_member_gift_profile(
    *,
    group_id: uuid.UUID,
    request_user: User,
    target_user_public_id: uuid.UUID,
) -> User:
    """
    Implementa la evaluación estricta de 4 pasos de `CanViewGiftProfile` en base de datos
    para prevenir vulnerabilidades IDOR:
    1. Ambos usuarios deben pertenecer al grupo con estado `APPROVED` -> sino 404.
    2. Si `request_user == target_user` -> PERMITIR.
    3. Si `group.exchange_type == 'ALL_TO_ALL'` -> PERMITIR.
    4. Si `group.exchange_type == 'SECRET_SANTA'` y `group.status == 'DRAWN'`:
       - Verificar `SecretSantaMatch(group=group, giver=request_user, receiver=target_user)`.
       - Si no existe -> 403 Forbidden con el mensaje oficial.
    """
    group = ExchangeGroup.objects.filter(id=group_id).first()
    if not group:
        raise NotFound("Grupo no encontrado.")

    viewer_membership = (
        GroupMembership.objects.select_related("user")
        .filter(
            group=group,
            user=request_user,
            status=GroupMembership.STATUS_APPROVED,
        )
        .first()
    )
    target_membership = (
        GroupMembership.objects.select_related("user")
        .filter(
            group=group,
            user__public_id=target_user_public_id,
            status=GroupMembership.STATUS_APPROVED,
        )
        .first()
    )

    # Paso 1: Si alguno de los dos no pertenece al grupo con estado APPROVED -> 404 Not Found
    if not viewer_membership or not target_membership:
        raise NotFound("Participante o grupo no encontrado.")

    target_user = target_membership.user

    # Paso 2: Siempre puede ver su propia ficha
    if request_user.id == target_user.id:
        return target_user

    # Paso 3: En grupos ALL_TO_ALL todos se regalan entre todos
    if group.exchange_type == ExchangeGroup.EXCHANGE_TYPE_ALL_TO_ALL:
        return target_user

    # Paso 4: En grupos SECRET_SANTA, solo puede ver la ficha de la persona asignada tras el sorteo
    if (
        group.exchange_type == ExchangeGroup.EXCHANGE_TYPE_SECRET_SANTA
        and group.status == ExchangeGroup.STATUS_DRAWN
    ):
        is_assigned_match = SecretSantaMatch.objects.filter(
            group=group,
            giver=request_user,
            receiver=target_user,
        ).exists()
        if is_assigned_match:
            return target_user

    raise PermissionDenied(
        "En modo Amigo Secreto solo puedes ver la ficha de la persona que te tocó en el sorteo."
    )

