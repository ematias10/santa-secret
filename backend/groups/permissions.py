"""Clases de permisos personalizados de DRF con prevención estricta de IDOR."""
from rest_framework.exceptions import NotFound, PermissionDenied
from rest_framework.permissions import BasePermission
from rest_framework.request import Request

from groups.models import ExchangeGroup, GroupMembership, SecretSantaMatch


class IsApprovedGroupMember(BasePermission):
    """Verifica que el usuario autenticado sea un miembro aprobado del grupo solicitado."""

    message = "Debes ser un participante aprobado de este grupo para ver su información."

    def has_permission(self, request: Request, view) -> bool:
        if not request.user or not request.user.is_authenticated:
            return False

        group_id = view.kwargs.get("group_id")
        if not group_id:
            return True

        is_approved = GroupMembership.objects.filter(
            group_id=group_id,
            user=request.user,
            status=GroupMembership.STATUS_APPROVED,
        ).exists()
        if not is_approved:
            raise NotFound("No se encontró el grupo o tu membresía aún está pendiente.")
        return True


class IsGroupAdmin(BasePermission):
    """Verifica que el usuario autenticado sea administrador aprobado del grupo."""

    message = "Solo la persona administradora del grupo puede realizar esta acción."

    def has_permission(self, request: Request, view) -> bool:
        if not request.user or not request.user.is_authenticated:
            return False

        group_id = view.kwargs.get("group_id")
        if not group_id:
            return False

        membership = GroupMembership.objects.filter(
            group_id=group_id,
            user=request.user,
            status=GroupMembership.STATUS_APPROVED,
        ).first()
        if not membership:
            raise NotFound("No se encontró el grupo.")
        if membership.role != GroupMembership.ROLE_ADMIN:
            raise PermissionDenied(self.message)
        return True


class CanViewGiftProfile(BasePermission):
    """
    Permiso que evalúa en orden las 4 reglas de acceso a la ficha de regalos:
    1. `request.user` y `target_user` pertenecen al `group_id` con estado `APPROVED` -> sino 404.
    2. `request.user == target_user` -> PERMITIR.
    3. `group.exchange_type == 'ALL_TO_ALL'` -> PERMITIR.
    4. `group.exchange_type == 'SECRET_SANTA'` y `group.status == 'DRAWN'`:
       - Permite solo si existe `SecretSantaMatch(group=group, giver=request.user, receiver=target_user)`.
       - En caso contrario -> 403 Forbidden con mensaje estricto.
    """

    message = "En modo Amigo Secreto solo puedes ver la ficha de la persona que te tocó en el sorteo."

    def has_permission(self, request: Request, view) -> bool:
        if not request.user or not request.user.is_authenticated:
            return False

        group_id = view.kwargs.get("group_id")
        user_public_id = view.kwargs.get("user_public_id")

        group = ExchangeGroup.objects.filter(id=group_id).first()
        if not group:
            raise NotFound("Grupo no encontrado.")

        viewer_membership = (
            GroupMembership.objects.select_related("user")
            .filter(
                group=group,
                user=request.user,
                status=GroupMembership.STATUS_APPROVED,
            )
            .first()
        )
        target_membership = (
            GroupMembership.objects.select_related("user")
            .filter(
                group=group,
                user__public_id=user_public_id,
                status=GroupMembership.STATUS_APPROVED,
            )
            .first()
        )

        if not viewer_membership or not target_membership:
            raise NotFound("Participante no encontrado en este grupo.")

        target_user = target_membership.user
        view.target_user = target_user

        if request.user.id == target_user.id:
            return True

        if group.exchange_type == ExchangeGroup.EXCHANGE_TYPE_ALL_TO_ALL:
            return True

        if (
            group.exchange_type == ExchangeGroup.EXCHANGE_TYPE_SECRET_SANTA
            and group.status == ExchangeGroup.STATUS_DRAWN
        ):
            if SecretSantaMatch.objects.filter(
                group=group,
                giver=request.user,
                receiver=target_user,
            ).exists():
                return True

        raise PermissionDenied(self.message)

