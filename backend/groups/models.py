"""Modelos de base de datos para grupos de intercambio, membresías, exclusiones y sorteos."""
import uuid

from django.conf import settings
from django.db import models
from django.db.models import F, Q


class ExchangeGroup(models.Model):
    """Grupo de intercambio navideño (Amigo Secreto o Regalos para Todos)."""

    EXCHANGE_TYPE_SECRET_SANTA = "SECRET_SANTA"
    EXCHANGE_TYPE_ALL_TO_ALL = "ALL_TO_ALL"
    EXCHANGE_TYPE_CHOICES = [
        (EXCHANGE_TYPE_SECRET_SANTA, "Amigo Secreto"),
        (EXCHANGE_TYPE_ALL_TO_ALL, "Regalos para Todos"),
    ]

    STATUS_OPEN = "OPEN"
    STATUS_DRAWN = "DRAWN"
    STATUS_CLOSED = "CLOSED"
    STATUS_CHOICES = [
        (STATUS_OPEN, "Abierto a registro"),
        (STATUS_DRAWN, "Sorteo realizado"),
        (STATUS_CLOSED, "Finalizado"),
    ]

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
        verbose_name="ID del Grupo",
    )
    name = models.CharField(
        max_length=100,
        verbose_name="Nombre del grupo",
    )
    description = models.TextField(
        blank=True,
        default="",
        verbose_name="Descripción o reglas del evento",
    )
    exchange_type = models.CharField(
        max_length=20,
        choices=EXCHANGE_TYPE_CHOICES,
        default=EXCHANGE_TYPE_SECRET_SANTA,
        verbose_name="Tipo de intercambio",
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_OPEN,
        verbose_name="Estado del grupo",
    )
    event_date = models.DateField(
        verbose_name="Fecha del intercambio",
    )
    budget_min = models.PositiveIntegerField(
        default=0,
        verbose_name="Presupuesto mínimo (CLP)",
    )
    budget_max = models.PositiveIntegerField(
        verbose_name="Presupuesto máximo (CLP)",
    )
    invite_token = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        db_index=True,
        verbose_name="Token de invitación",
    )
    requires_approval = models.BooleanField(
        default=False,
        verbose_name="Requiere aprobación del administrador",
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="created_groups",
        verbose_name="Creado por",
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Fecha de creación",
    )

    class Meta:
        verbose_name = "Grupo de Intercambio"
        verbose_name_plural = "Grupos de Intercambio"
        ordering = ["-created_at"]

    def __str__(self) -> str:
        """Representación legible del grupo de intercambio."""
        return f"{self.name} ({self.get_status_display()})"


class GroupMembership(models.Model):
    """Relación de pertenencia y rol de un usuario dentro de un grupo de intercambio."""

    ROLE_ADMIN = "ADMIN"
    ROLE_MEMBER = "MEMBER"
    ROLE_CHOICES = [
        (ROLE_ADMIN, "Administrador"),
        (ROLE_MEMBER, "Participante"),
    ]

    STATUS_PENDING = "PENDING"
    STATUS_APPROVED = "APPROVED"
    STATUS_CHOICES = [
        (STATUS_PENDING, "Pendiente"),
        (STATUS_APPROVED, "Aprobado"),
    ]

    group = models.ForeignKey(
        ExchangeGroup,
        on_delete=models.CASCADE,
        related_name="memberships",
        verbose_name="Grupo",
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="group_memberships",
        verbose_name="Usuario",
    )
    role = models.CharField(
        max_length=15,
        choices=ROLE_CHOICES,
        default=ROLE_MEMBER,
        verbose_name="Rol",
    )
    status = models.CharField(
        max_length=15,
        choices=STATUS_CHOICES,
        default=STATUS_APPROVED,
        verbose_name="Estado de membresía",
    )
    joined_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Fecha de ingreso",
    )
    whatsapp_sent_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name="Link enviado por WhatsApp",
    )

    class Meta:
        verbose_name = "Membresía de Grupo"
        verbose_name_plural = "Membresías de Grupo"
        ordering = ["joined_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["group", "user"],
                name="unique_user_per_group",
            )
        ]

    def __str__(self) -> str:
        """Representación legible de la membresía."""
        return f"{self.user} en {self.group.name} ({self.role})"


class ExclusionRule(models.Model):
    """Restricción de sorteo para evitar que un participante específico le regale a otro."""

    group = models.ForeignKey(
        ExchangeGroup,
        on_delete=models.CASCADE,
        related_name="exclusions",
        verbose_name="Grupo",
    )
    giver = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="excluded_from_giving",
        verbose_name="Quien regala",
    )
    excluded_receiver = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="excluded_from_receiving",
        verbose_name="Excluido de recibir de este participante",
    )

    class Meta:
        verbose_name = "Regla de Exclusión"
        verbose_name_plural = "Reglas de Exclusión"
        constraints = [
            models.UniqueConstraint(
                fields=["group", "giver", "excluded_receiver"],
                name="unique_exclusion_rule",
            )
        ]

    def __str__(self) -> str:
        """Representación legible de la restricción."""
        return f"{self.giver} no regala a {self.excluded_receiver} ({self.group.name})"


class SecretSantaMatch(models.Model):
    """Asignación resultante del sorteo de Amigo Secreto."""

    group = models.ForeignKey(
        ExchangeGroup,
        on_delete=models.CASCADE,
        related_name="matches",
        verbose_name="Grupo",
    )
    giver = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="giving_matches",
        verbose_name="Amigo Secreto (Quien regala)",
    )
    receiver = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="receiving_matches",
        verbose_name="Destinatario (Quien recibe)",
    )
    is_revealed_by_giver = models.BooleanField(
        default=False,
        verbose_name="Revelado por el participante",
    )
    revealed_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name="Fecha de revelación",
    )

    class Meta:
        verbose_name = "Emparejamiento de Amigo Secreto"
        verbose_name_plural = "Emparejamientos de Amigo Secreto"
        constraints = [
            models.UniqueConstraint(
                fields=["group", "giver"],
                name="one_receiver_per_giver_in_group",
            ),
            models.UniqueConstraint(
                fields=["group", "receiver"],
                name="one_giver_per_receiver_in_group",
            ),
            models.CheckConstraint(
                condition=~Q(giver=F("receiver")),
                name="prevent_self_match",
            ),
        ]

    def __str__(self) -> str:
        """Representación segura del emparejamiento."""
        return f"Sorteo en {self.group.name} - Participante {self.giver_id}"

