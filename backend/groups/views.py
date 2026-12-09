"""Vistas de API para grupos de intercambio, invitaciones, sorteos y fichas de regalo."""
from django.conf import settings
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from groups.permissions import (
    CanViewGiftProfile,
    IsApprovedGroupMember,
    IsGroupAdmin,
)
from groups.selectors import (
    get_authorized_member_gift_profile,
    get_group_for_approved_member,
    get_my_secret_santa_match,
    get_public_invite_preview,
    get_user_groups_queryset,
)
from groups.serializers import (
    BulkManagedMembersSerializer,
    UpdateManagedMemberSerializer,
    CreateExchangeGroupSerializer,
    CreateExclusionRuleSerializer,
    ExchangeGroupDetailSerializer,
    ExchangeGroupListSerializer,
    ExclusionRuleSerializer,
    GroupMemberItemSerializer,
    SecretSantaMatchSerializer,
)
from groups.services.draw_service import execute_secret_santa_draw
from groups.services.family_service import (
    build_whatsapp_messages,
    bulk_add_managed_members,
    get_my_assignments,
    mark_whatsapp_sent,
    regenerate_member_whatsapp_message,
    remove_group_member,
    update_managed_member,
)
from groups.services.group_service import (
    approve_pending_member,
    create_exchange_group,
    create_exclusion_rule,
    join_group_by_invite_token,
    reveal_match_for_giver,
)
from users.serializers import UserGiftProfileSerializer


class PublicInvitePreviewAPIView(APIView):
    """
    Endpoint público de solo lectura mínima para una invitación (`/api/v1/invites/{invite_token}/`).
    Devuelve únicamente `group_name`, `created_by_name`, `event_date`, `member_count` y presupuesto.
    Jamás expone miembros ni perfiles.
    """

    permission_classes = [AllowAny]

    def get(self, request: Request, invite_token: str) -> Response:
        preview_data = get_public_invite_preview(invite_token=invite_token)
        return Response(preview_data, status=status.HTTP_200_OK)


class JoinGroupByInviteAPIView(APIView):
    """Une al usuario autenticado al grupo mediante su `invite_token` o código corto."""

    permission_classes = [IsAuthenticated]

    def post(self, request: Request, invite_token: str) -> Response:
        membership, created = join_group_by_invite_token(
            user=request.user,
            invite_token=invite_token,
        )
        msg = (
            "Solicitud enviada. El administrador del grupo debe aprobar tu ingreso."
            if membership.status == "PENDING"
            else "¡Te has unido al intercambio navideño!"
        )
        if not created:
            msg = "Ya formas parte de este grupo de intercambio."

        return Response(
            {
                "message": msg,
                "group_id": str(membership.group_id),
                "membership_status": membership.status,
                "role": membership.role,
            },
            status=status.HTTP_201_CREATED if created else status.HTTP_200_OK,
        )


class ExchangeGroupListCreateAPIView(APIView):
    """Lista los grupos del usuario en sesión o crea un nuevo grupo de intercambio."""

    permission_classes = [IsAuthenticated]

    def get(self, request: Request) -> Response:
        groups_qs = get_user_groups_queryset(user=request.user)
        serializer = ExchangeGroupListSerializer(
            groups_qs, many=True, context={"request": request}
        )
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request: Request) -> Response:
        serializer = CreateExchangeGroupSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        group = create_exchange_group(
            creator=request.user,
            group_data=serializer.validated_data,
        )
        hydrated_group = get_group_for_approved_member(
            group_id=group.id, user=request.user
        )
        return Response(
            ExchangeGroupDetailSerializer(
                hydrated_group, context={"request": request}
            ).data,
            status=status.HTTP_201_CREATED,
        )


class ExchangeGroupDetailAPIView(APIView):
    """
    Devuelve los detalles del grupo y la lista básica de participantes
    (solo nombre, avatar y si ya completó su ficha) usando `prefetch_related('memberships__user')`.
    """

    permission_classes = [IsApprovedGroupMember]

    def get(self, request: Request, group_id) -> Response:
        group = get_group_for_approved_member(group_id=group_id, user=request.user)
        serializer = ExchangeGroupDetailSerializer(
            group, context={"request": request}
        )
        return Response(serializer.data, status=status.HTTP_200_OK)


class ExecuteGroupDrawAPIView(APIView):
    """Ejecuta el algoritmo de sorteo de Amigo Secreto y cambia el estado del grupo a `DRAWN`."""

    permission_classes = [IsGroupAdmin]

    def post(self, request: Request, group_id) -> Response:
        matches = execute_secret_santa_draw(group_id=group_id)
        return Response(
            {
                "message": "¡Sorteo realizado con éxito! Cada participante ya tiene su Amigo Secreto.",
                "status": "DRAWN",
                "total_matches": len(matches),
            },
            status=status.HTTP_200_OK,
        )


class GroupExclusionCreateAPIView(APIView):
    """Permite al administrador del grupo añadir reglas de exclusión antes del sorteo."""

    permission_classes = [IsGroupAdmin]

    def post(self, request: Request, group_id) -> Response:
        group = get_group_for_approved_member(group_id=group_id, user=request.user)
        serializer = CreateExclusionRuleSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        rules = create_exclusion_rule(
            group=group,
            giver_public_id=serializer.validated_data["giver_public_id"],
            excluded_receiver_public_id=serializer.validated_data[
                "excluded_receiver_public_id"
            ],
            bidirectional=serializer.validated_data.get("bidirectional", True),
        )
        return Response(
            ExclusionRuleSerializer(rules, many=True).data,
            status=status.HTTP_201_CREATED,
        )


class GroupApproveMemberAPIView(APIView):
    """Permite al administrador aprobar a un participante pendiente."""

    permission_classes = [IsGroupAdmin]

    def post(self, request: Request, group_id, user_public_id) -> Response:
        group = get_group_for_approved_member(group_id=group_id, user=request.user)
        membership = approve_pending_member(
            group=group, member_public_id=user_public_id
        )
        return Response(
            GroupMemberItemSerializer(membership).data,
            status=status.HTTP_200_OK,
        )


class MySecretSantaMatchAPIView(APIView):
    """
    En grupos `SECRET_SANTA` con estado `DRAWN`, devuelve el perfil completo de regalos
    del `receiver` asignado al `request.user`.
    """

    permission_classes = [IsApprovedGroupMember]

    def get(self, request: Request, group_id) -> Response:
        group = get_group_for_approved_member(group_id=group_id, user=request.user)
        match = get_my_secret_santa_match(group=group, user=request.user)
        serializer = SecretSantaMatchSerializer(match)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request: Request, group_id) -> Response:
        """Marca la tarjeta del Amigo Secreto como revelada (`is_revealed_by_giver = True`)."""
        group = get_group_for_approved_member(group_id=group_id, user=request.user)
        match = get_my_secret_santa_match(group=group, user=request.user)
        updated_match = reveal_match_for_giver(match=match)
        serializer = SecretSantaMatchSerializer(updated_match)
        return Response(serializer.data, status=status.HTTP_200_OK)


class GroupMemberGiftProfileAPIView(APIView):
    """
    Devuelve la ficha de tallas y deseos de un integrante específico aplicando
    protección estricta contra IDOR (`CanViewGiftProfile`).
    """

    permission_classes = [CanViewGiftProfile]

    def get(self, request: Request, group_id, user_public_id) -> Response:
        target_user = get_authorized_member_gift_profile(
            group_id=group_id,
            request_user=request.user,
            target_user_public_id=user_public_id,
        )
        serializer = UserGiftProfileSerializer(target_user)
        return Response(serializer.data, status=status.HTTP_200_OK)



# ---------------------------------------------------------------------------
# Familiares gestionados por el administrador y envío por WhatsApp
# ---------------------------------------------------------------------------


def _frontend_base_url(request: Request) -> str:
    """URL pública del frontend para armar los links personales."""
    if settings.FRONTEND_BASE_URL:
        return settings.FRONTEND_BASE_URL
    origin = request.headers.get("Origin", "").rstrip("/")
    if origin:
        return origin
    return request.build_absolute_uri("/").rstrip("/")


def _admin_member_data(membership) -> dict:
    return GroupMemberItemSerializer(
        membership, context={"viewer_is_admin": True}
    ).data


class GroupBulkMembersAPIView(APIView):
    """El administrador registra varios familiares de una vez (`POST /groups/{id}/members/bulk/`)."""

    permission_classes = [IsGroupAdmin]

    def post(self, request: Request, group_id) -> Response:
        group = get_group_for_approved_member(group_id=group_id, user=request.user)
        serializer = BulkManagedMembersSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        memberships = bulk_add_managed_members(
            group=group, members_data=serializer.validated_data["members"]
        )
        return Response(
            {
                "message": f"Se agregaron {len(memberships)} personas al grupo.",
                "members": [_admin_member_data(m) for m in memberships],
            },
            status=status.HTTP_201_CREATED,
        )


class GroupMemberManageAPIView(APIView):
    """Editar (`PATCH`) o quitar (`DELETE`) a un participante del grupo."""

    permission_classes = [IsGroupAdmin]

    def patch(self, request: Request, group_id, user_public_id) -> Response:
        group = get_group_for_approved_member(group_id=group_id, user=request.user)
        serializer = UpdateManagedMemberSerializer(data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        membership = update_managed_member(
            group=group,
            member_public_id=user_public_id,
            data=serializer.validated_data,
        )
        return Response(_admin_member_data(membership), status=status.HTTP_200_OK)

    def delete(self, request: Request, group_id, user_public_id) -> Response:
        group = get_group_for_approved_member(group_id=group_id, user=request.user)
        remove_group_member(
            group=group, member_public_id=user_public_id, acting_user=request.user
        )
        return Response(status=status.HTTP_204_NO_CONTENT)


class GroupWhatsAppMessagesAPIView(APIView):
    """Solo admin y después del sorteo: mensajes y links `wa.me` de cada participante."""

    permission_classes = [IsGroupAdmin]

    def get(self, request: Request, group_id) -> Response:
        group = get_group_for_approved_member(group_id=group_id, user=request.user)
        items = build_whatsapp_messages(group=group, base_url=_frontend_base_url(request))
        response = Response({"group_name": group.name, "members": items})
        response["Cache-Control"] = "no-store"
        return response


class GroupMemberWhatsAppAPIView(APIView):
    """Regenera el PIN y el mensaje de una persona (`POST`) para reenviarlo."""

    permission_classes = [IsGroupAdmin]

    def post(self, request: Request, group_id, user_public_id) -> Response:
        group = get_group_for_approved_member(group_id=group_id, user=request.user)
        item = regenerate_member_whatsapp_message(
            group=group,
            member_public_id=user_public_id,
            base_url=_frontend_base_url(request),
        )
        response = Response(item)
        response["Cache-Control"] = "no-store"
        return response


class GroupMemberWhatsAppSentAPIView(APIView):
    """Marca (`POST`) o desmarca (`DELETE`) el WhatsApp de una persona como enviado."""

    permission_classes = [IsGroupAdmin]

    def post(self, request: Request, group_id, user_public_id) -> Response:
        group = get_group_for_approved_member(group_id=group_id, user=request.user)
        membership = mark_whatsapp_sent(group=group, member_public_id=user_public_id)
        return Response({"whatsapp_sent_at": membership.whatsapp_sent_at})

    def delete(self, request: Request, group_id, user_public_id) -> Response:
        group = get_group_for_approved_member(group_id=group_id, user=request.user)
        membership = mark_whatsapp_sent(
            group=group, member_public_id=user_public_id, sent=False
        )
        return Response({"whatsapp_sent_at": membership.whatsapp_sent_at})


class MyAssignmentsAPIView(APIView):
    """Vista simple para familiares: a quién le regalo en cada grupo (solo la propia asignación)."""

    permission_classes = [IsAuthenticated]

    def get(self, request: Request) -> Response:
        data = []
        for entry in get_my_assignments(user=request.user):
            group = entry["group"]
            match = entry["match"]
            data.append(
                {
                    "group_id": str(group.id),
                    "group_name": group.name,
                    "event_date": group.event_date,
                    "budget_min": group.budget_min,
                    "budget_max": group.budget_max,
                    "exchange_type": group.exchange_type,
                    "status": group.status,
                    "is_admin": entry["membership"].role == "ADMIN",
                    "receiver": UserGiftProfileSerializer(match.receiver).data
                    if match
                    else None,
                }
            )
        return Response(data)
