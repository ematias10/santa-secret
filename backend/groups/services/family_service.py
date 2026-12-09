"""Servicios para miembros familiares gestionados por el administrador y envío por WhatsApp."""
import uuid
from typing import Any
from urllib.parse import quote

from django.db import transaction
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework.exceptions import ValidationError

from groups.models import ExchangeGroup, GroupMembership, SecretSantaMatch
from users.models import User
from users.services import ensure_access_token, normalize_chilean_phone, reset_user_pin


def _require_open_group(group: ExchangeGroup) -> None:
    if group.status != ExchangeGroup.STATUS_OPEN:
        raise ValidationError(
            {"detail": "Solo se pueden modificar participantes antes de realizar el sorteo."}
        )


def _clean_name(value: Any, field: str, label: str) -> str:
    clean = str(value or "").strip()
    if not clean:
        raise ValidationError({field: f"{label} es obligatorio."})
    if len(clean) > 150:
        raise ValidationError({field: f"{label} es demasiado largo."})
    return clean


@transaction.atomic
def bulk_add_managed_members(
    *, group: ExchangeGroup, members_data: list[dict[str, Any]]
) -> list[GroupMembership]:
    """
    Registra varios familiares de una vez (nombre, apellido, teléfono).
    Si el teléfono ya pertenece a una cuenta existente, esa cuenta se suma al grupo.
    Toda la operación falla si hay algún dato inválido o un teléfono repetido.
    """
    _require_open_group(group)
    if not members_data:
        raise ValidationError({"detail": "Agrega al menos una persona."})
    if len(members_data) > 100:
        raise ValidationError({"detail": "Puedes agregar hasta 100 personas a la vez."})

    errors: list[str] = []
    prepared: list[tuple[str, str, str]] = []
    seen_phones: set[str] = set()
    for index, item in enumerate(members_data, start=1):
        try:
            first_name = _clean_name(item.get("first_name"), "first_name", "El nombre")
            last_name = str(item.get("last_name") or "").strip()[:150]
            phone = normalize_chilean_phone(item.get("phone", ""))
        except ValidationError as exc:
            detail = exc.detail
            message = next(iter(detail.values())) if isinstance(detail, dict) else detail
            if isinstance(message, list):
                message = message[0]
            errors.append(f"Fila {index}: {message}")
            continue
        if phone in seen_phones:
            errors.append(f"Fila {index}: el teléfono {phone} está repetido en la lista.")
            continue
        seen_phones.add(phone)
        prepared.append((first_name, last_name, phone))

    existing_users = {u.phone: u for u in User.objects.filter(phone__in=seen_phones)}
    member_ids = set(
        GroupMembership.objects.filter(
            group=group, user__phone__in=seen_phones
        ).values_list("user__phone", flat=True)
    )
    for _, _, phone in prepared:
        if phone in member_ids:
            errors.append(f"El teléfono {phone} ya está en este grupo.")

    if errors:
        raise ValidationError({"detail": errors[0], "errors": errors})

    memberships: list[GroupMembership] = []
    for first_name, last_name, phone in prepared:
        user = existing_users.get(phone)
        if user is None:
            user = User(
                first_name=first_name,
                last_name=last_name,
                phone=phone,
                email=None,
                is_managed_member=True,
                avatar_seed=f"santa-{uuid.uuid4().hex[:8]}",
            )
            user.set_unusable_password()
            user.save()
        memberships.append(
            GroupMembership.objects.create(
                group=group,
                user=user,
                role=GroupMembership.ROLE_MEMBER,
                status=GroupMembership.STATUS_APPROVED,
            )
        )
    return memberships


def _get_membership(group: ExchangeGroup, member_public_id: uuid.UUID) -> GroupMembership:
    return get_object_or_404(
        GroupMembership.objects.select_related("user", "group"),
        group=group,
        user__public_id=member_public_id,
    )


@transaction.atomic
def update_managed_member(
    *, group: ExchangeGroup, member_public_id: uuid.UUID, data: dict[str, Any]
) -> GroupMembership:
    """Corrige nombre, apellido o teléfono de un familiar gestionado por el administrador."""
    membership = _get_membership(group, member_public_id)
    user = membership.user
    if not user.is_managed_member:
        raise ValidationError(
            {"detail": "Solo puedes editar a familiares que registraste tú. Esta persona maneja su propia cuenta."}
        )
    if "first_name" in data:
        user.first_name = _clean_name(data["first_name"], "first_name", "El nombre")
    if "last_name" in data:
        user.last_name = str(data["last_name"] or "").strip()[:150]
    if "phone" in data:
        phone = normalize_chilean_phone(data["phone"])
        if User.objects.filter(phone=phone).exclude(id=user.id).exists():
            raise ValidationError({"phone": "Ese teléfono ya pertenece a otra persona."})
        user.phone = phone
    user.save()
    return membership


@transaction.atomic
def remove_group_member(
    *, group: ExchangeGroup, member_public_id: uuid.UUID, acting_user: User
) -> None:
    """Quita a un participante del grupo antes del sorteo."""
    _require_open_group(group)
    membership = _get_membership(group, member_public_id)
    if membership.user_id == acting_user.id:
        raise ValidationError({"detail": "No puedes quitarte a ti mismo del grupo."})
    if membership.role == GroupMembership.ROLE_ADMIN:
        raise ValidationError({"detail": "No puedes quitar a otra persona administradora."})
    user = membership.user
    group.exclusions.filter(giver=user).delete()
    group.exclusions.filter(excluded_receiver=user).delete()
    membership.delete()
    if user.is_managed_member and not user.group_memberships.exists():
        user.delete()


def _build_message(
    *, user: User, group: ExchangeGroup, base_url: str, pin: str | None
) -> tuple[str, str]:
    link = f"{base_url}/s/{user.access_token}"
    lines = [
        f"Hola {user.first_name.strip() or 'familia'}!",
        f"Ya se hizo el sorteo del Amigo Secreto «{group.name}».",
        "",
        "Toca este link para ver a quién le regalas:",
        link,
        "",
        "*IMPORTANTE: Al entrar al link también podrás anotar tus tallas, gustos y qué regalo te gustaría recibir para ayudar a tu Amigo Secreto.*",
    ]
    if pin:
        lines += [
            "",
            "*Si el link no abre, entra al siguiente enlace, escribe tu número de teléfono y este PIN:*",
            f"{base_url}/entrar",
            f"*PIN: {pin}*",
        ]
    lines += ["", "¡Es secreto, no se lo cuentes a nadie!"]
    text = "\n".join(lines)
    wa_number = (user.phone or "").lstrip("+")
    return text, f"https://wa.me/{wa_number}?text={quote(text, encoding='utf-8')}"


def _require_drawn(group: ExchangeGroup) -> None:
    if group.status != ExchangeGroup.STATUS_DRAWN:
        raise ValidationError(
            {"detail": "Los mensajes de WhatsApp estarán disponibles después del sorteo."}
        )


def _message_item(
    membership: GroupMembership, group: ExchangeGroup, base_url: str, pin: str | None
) -> dict[str, Any]:
    user = membership.user
    item: dict[str, Any] = {
        "public_id": str(user.public_id),
        "name": user.display_name,
        "phone": user.phone,
        "is_managed_member": user.is_managed_member,
        "is_profile_complete": user.is_profile_complete,
        "whatsapp_sent_at": membership.whatsapp_sent_at,
        "pin": pin,
        "message": None,
        "whatsapp_url": None,
    }
    if user.phone:
        ensure_access_token(user)
        item["message"], item["whatsapp_url"] = _build_message(
            user=user, group=group, base_url=base_url, pin=pin
        )
    return item


@transaction.atomic
def build_whatsapp_messages(*, group: ExchangeGroup, base_url: str) -> list[dict[str, Any]]:
    """
    Arma el mensaje y el link `wa.me` de cada participante después del sorteo.
    Como solo se guarda el hash del PIN, se genera un PIN nuevo para quienes
    aún no tienen el mensaje marcado como enviado.
    """
    _require_drawn(group)
    memberships = (
        GroupMembership.objects.select_related("user")
        .filter(group=group, status=GroupMembership.STATUS_APPROVED)
        .order_by("user__first_name")
    )
    items = []
    for membership in memberships:
        pin = None
        if membership.user.phone and membership.whatsapp_sent_at is None:
            pin = reset_user_pin(membership.user)
        items.append(_message_item(membership, group, base_url, pin))
    return items


@transaction.atomic
def regenerate_member_whatsapp_message(
    *, group: ExchangeGroup, member_public_id: uuid.UUID, base_url: str
) -> dict[str, Any]:
    """Genera un PIN nuevo para un participante y devuelve su mensaje para reenviarlo."""
    _require_drawn(group)
    membership = _get_membership(group, member_public_id)
    if not membership.user.phone:
        raise ValidationError({"detail": "Esta persona no tiene teléfono registrado."})
    pin = reset_user_pin(membership.user)
    return _message_item(membership, group, base_url, pin)


@transaction.atomic
def mark_whatsapp_sent(
    *, group: ExchangeGroup, member_public_id: uuid.UUID, sent: bool = True
) -> GroupMembership:
    """Marca (o desmarca) el mensaje de WhatsApp como enviado."""
    membership = _get_membership(group, member_public_id)
    membership.whatsapp_sent_at = timezone.now() if sent else None
    membership.save(update_fields=["whatsapp_sent_at"])
    return membership


def get_my_assignments(*, user: User) -> list[dict[str, Any]]:
    """Devuelve, por cada grupo aprobado del usuario, a quién le regala (solo su propia asignación)."""
    memberships = list(
        GroupMembership.objects.select_related("group")
        .filter(user=user, status=GroupMembership.STATUS_APPROVED)
        .order_by("-group__event_date")
    )
    matches = {
        m.group_id: m
        for m in SecretSantaMatch.objects.select_related("receiver").filter(
            giver=user, group_id__in=[ms.group_id for ms in memberships]
        )
    }
    return [
        {"membership": ms, "group": ms.group, "match": matches.get(ms.group_id)}
        for ms in memberships
    ]
