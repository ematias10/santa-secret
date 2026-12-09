"""Serializadores de API para grupos de intercambio, invitaciones y sorteos."""
from rest_framework import serializers

from groups.models import (
    ExchangeGroup,
    ExclusionRule,
    GroupMembership,
    SecretSantaMatch,
)
from users.serializers import UserBasicSummarySerializer, UserGiftProfileSerializer


class CreateExchangeGroupSerializer(serializers.ModelSerializer):
    """Serializador de entrada para crear un nuevo grupo de intercambio."""

    class Meta:
        model = ExchangeGroup
        fields = (
            "name",
            "description",
            "exchange_type",
            "event_date",
            "budget_min",
            "budget_max",
            "requires_approval",
        )


class GroupMemberItemSerializer(serializers.ModelSerializer):
    """Serializa la información básica de un participante dentro de un grupo sin exponer IDs internos."""

    public_id = serializers.UUIDField(source="user.public_id", read_only=True)
    name = serializers.SerializerMethodField()
    avatar_seed = serializers.CharField(source="user.avatar_seed", read_only=True)
    is_profile_complete = serializers.BooleanField(
        source="user.is_profile_complete", read_only=True
    )
    last_name = serializers.CharField(source="user.last_name", read_only=True)
    admin_info = serializers.SerializerMethodField()

    class Meta:
        model = GroupMembership
        fields = (
            "public_id",
            "name",
            "last_name",
            "avatar_seed",
            "is_profile_complete",
            "role",
            "status",
            "joined_at",
            "admin_info",
        )
        read_only_fields = fields

    def get_admin_info(self, obj: GroupMembership) -> dict | None:
        """Datos de contacto y envío visibles solo para la persona administradora."""
        if not self.context.get("viewer_is_admin"):
            return None
        return {
            "phone": obj.user.phone,
            "is_managed_member": obj.user.is_managed_member,
            "whatsapp_sent_at": obj.whatsapp_sent_at,
        }

    def get_name(self, obj: GroupMembership) -> str:
        """Devuelve el nombre visible del participante."""
        return obj.user.first_name.strip() or (obj.user.email or "").split("@")[0]


class ExclusionRuleSerializer(serializers.ModelSerializer):
    """Serializa una restricción de sorteo usando UUIDs públicos de los participantes."""

    giver_public_id = serializers.UUIDField(source="giver.public_id", read_only=True)
    giver_name = serializers.SerializerMethodField()
    excluded_receiver_public_id = serializers.UUIDField(
        source="excluded_receiver.public_id", read_only=True
    )
    excluded_receiver_name = serializers.SerializerMethodField()

    class Meta:
        model = ExclusionRule
        fields = (
            "giver_public_id",
            "giver_name",
            "excluded_receiver_public_id",
            "excluded_receiver_name",
        )
        read_only_fields = fields

    def get_giver_name(self, obj: ExclusionRule) -> str:
        return obj.giver.first_name.strip() or (obj.giver.email or "").split("@")[0]

    def get_excluded_receiver_name(self, obj: ExclusionRule) -> str:
        return (
            obj.excluded_receiver.first_name.strip()
            or (obj.excluded_receiver.email or "").split("@")[0]
        )


class CreateExclusionRuleSerializer(serializers.Serializer):
    """Serializador de entrada para crear una regla de exclusión en el sorteo."""

    giver_public_id = serializers.UUIDField()
    excluded_receiver_public_id = serializers.UUIDField()
    bidirectional = serializers.BooleanField(default=True, required=False)


class ExchangeGroupListSerializer(serializers.ModelSerializer):
    """Serializador resumido para la lista de grupos del usuario."""

    created_by_name = serializers.SerializerMethodField()
    member_count = serializers.SerializerMethodField()
    my_role = serializers.SerializerMethodField()
    my_membership_status = serializers.SerializerMethodField()

    class Meta:
        model = ExchangeGroup
        fields = (
            "id",
            "name",
            "description",
            "exchange_type",
            "status",
            "event_date",
            "budget_min",
            "budget_max",
            "invite_token",
            "requires_approval",
            "created_by_name",
            "member_count",
            "my_role",
            "my_membership_status",
            "created_at",
        )
        read_only_fields = fields

    def get_created_by_name(self, obj: ExchangeGroup) -> str:
        return obj.created_by.first_name.strip() or (obj.created_by.email or "").split("@")[0]

    def get_member_count(self, obj: ExchangeGroup) -> int:
        if hasattr(obj, "approved_member_count"):
            return obj.approved_member_count
        return sum(
            1
            for m in obj.memberships.all()
            if m.status == GroupMembership.STATUS_APPROVED
        )

    def get_my_role(self, obj: ExchangeGroup) -> str | None:
        request = self.context.get("request")
        if not request or not request.user.is_authenticated:
            return None
        for m in obj.memberships.all():
            if m.user_id == request.user.id:
                return m.role
        return None

    def get_my_membership_status(self, obj: ExchangeGroup) -> str | None:
        request = self.context.get("request")
        if not request or not request.user.is_authenticated:
            return None
        for m in obj.memberships.all():
            if m.user_id == request.user.id:
                return m.status
        return None


class ExchangeGroupDetailSerializer(ExchangeGroupListSerializer):
    """Serializador detallado de un grupo con sus participantes y exclusiones."""

    members = serializers.SerializerMethodField()
    exclusions = ExclusionRuleSerializer(many=True, read_only=True)
    created_by = UserBasicSummarySerializer(read_only=True)

    class Meta(ExchangeGroupListSerializer.Meta):
        fields = ExchangeGroupListSerializer.Meta.fields + (
            "created_by",
            "members",
            "exclusions",
        )

    def get_members(self, obj: ExchangeGroup) -> list[dict]:
        """Devuelve la lista de miembros utilizando el prefetch de `memberships__user`."""
        memberships = obj.memberships.all()
        request = self.context.get("request")
        viewer_is_admin = bool(
            request
            and request.user.is_authenticated
            and any(
                m.user_id == request.user.id and m.role == GroupMembership.ROLE_ADMIN
                for m in memberships
            )
        )
        return GroupMemberItemSerializer(
            memberships, many=True, context={"viewer_is_admin": viewer_is_admin}
        ).data


class SecretSantaMatchSerializer(serializers.ModelSerializer):
    """Serializa el resultado del sorteo para el participante autenticado."""

    group_id = serializers.UUIDField(source="group.id", read_only=True)
    group_name = serializers.CharField(source="group.name", read_only=True)
    receiver = UserGiftProfileSerializer(read_only=True)

    class Meta:
        model = SecretSantaMatch
        fields = (
            "group_id",
            "group_name",
            "is_revealed_by_giver",
            "revealed_at",
            "receiver",
        )
        read_only_fields = fields



class ManagedMemberInputSerializer(serializers.Serializer):
    """Datos de un familiar que registra el administrador."""

    first_name = serializers.CharField(max_length=150)
    last_name = serializers.CharField(max_length=150, required=False, allow_blank=True)
    phone = serializers.CharField(max_length=30)


class BulkManagedMembersSerializer(serializers.Serializer):
    """Lista de familiares para el registro masivo."""

    members = ManagedMemberInputSerializer(many=True)


class UpdateManagedMemberSerializer(serializers.Serializer):
    """Campos editables de un familiar gestionado."""

    first_name = serializers.CharField(max_length=150, required=False)
    last_name = serializers.CharField(max_length=150, required=False, allow_blank=True)
    phone = serializers.CharField(max_length=30, required=False)
