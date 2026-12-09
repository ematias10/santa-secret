"""Capa de servicios de negocio para la gestión de usuarios y fichas de regalo."""
import re
import secrets
import uuid
from datetime import timedelta
from typing import Any

from django.contrib.auth.hashers import check_password, make_password
from django.db import transaction
from django.utils import timezone
from rest_framework.exceptions import AuthenticationFailed, Throttled, ValidationError

from users.models import User


@transaction.atomic
def register_user(
    *,
    email: str,
    name: str,
    password: str,
    avatar_seed: str = "",
) -> User:
    """Registra un nuevo usuario validando unicidad de correo electrónico."""
    normalized_email = email.strip().lower()
    if User.objects.filter(email__iexact=normalized_email).exists():
        raise ValidationError(
            {"email": "Ya existe una cuenta registrada con este correo electrónico."}
        )

    clean_name = name.strip()
    if not clean_name:
        raise ValidationError({"name": "El nombre es obligatorio para registrarte."})

    seed = avatar_seed.strip() or f"santa-{uuid.uuid4().hex[:8]}"
    user = User.objects.create_user(
        email=normalized_email,
        password=password,
        first_name=clean_name,
        avatar_seed=seed,
    )
    return user


@transaction.atomic
def update_user_gift_profile(*, user: User, profile_data: dict[str, Any]) -> User:
    """Actualiza los datos de perfil y tallas de regalo del usuario en sesión."""
    allowed_fields = (
        "first_name",
        "last_name",
        "avatar_seed",
        "shirt_size",
        "pants_size",
        "shoe_size",
        "favorite_colors",
        "interests_and_hobbies",
        "dislikes_and_allergies",
        "wishlist_notes",
    )

    if "name" in profile_data:
        user.first_name = str(profile_data["name"]).strip()

    for field in allowed_fields:
        if field in profile_data:
            setattr(user, field, str(profile_data[field]).strip())

    user.save()
    return user



# ---------------------------------------------------------------------------
# Miembros familiares: teléfono, link personal y PIN de respaldo
# ---------------------------------------------------------------------------

PIN_MAX_FAILED_ATTEMPTS = 5
PIN_LOCK_MINUTES = 15


def normalize_chilean_phone(raw_phone: str) -> str:
    """
    Normaliza un teléfono al formato internacional E.164 (`+...`).
    - Si es chileno (ej: `9 1234 5678`, `12345678`, `+56 9 1234 5678`), lo normaliza a `+569XXXXXXXX`.
    - Si incluye código de otro país (ej: `+54 9 11 1234 5678` de Argentina), acepta entre 8 y 15 dígitos (`+5491112345678`).
    """
    raw = str(raw_phone or "").strip()
    digits = re.sub(r"\D", "", raw)

    # Caso chileno explícito o local sin código de país
    if raw.startswith("+56") or (not raw.startswith("+") and (len(digits) in (8, 9) or (digits.startswith("56") and len(digits) == 11))):
        if digits.startswith("56") and len(digits) == 11:
            digits = digits[2:]
        if len(digits) == 8:
            digits = f"9{digits}"
        if len(digits) == 9 and digits.startswith("9"):
            return f"+56{digits}"

    # Caso internacional (ej: Argentina +54..., España +34..., USA +1...)
    if 8 <= len(digits) <= 15:
        return f"+{digits}"

    raise ValidationError(
        {"phone": f"El teléfono «{raw_phone}» no es válido. Usa formato chileno (9 1234 5678) o internacional con + (ej: +54 9 11 1234 5678)."}
    )


def regenerate_access_token(user: User) -> str:
    """Genera (o regenera) el token del link personal del usuario."""
    user.access_token = secrets.token_urlsafe(32)
    user.save(update_fields=["access_token"])
    return user.access_token


def ensure_access_token(user: User) -> str:
    """Devuelve el token del link personal, creándolo si aún no existe."""
    if not user.access_token:
        return regenerate_access_token(user)
    return user.access_token


def reset_user_pin(user: User) -> str:
    """Genera un PIN nuevo de 4 dígitos. Solo se guarda su hash; el PIN se devuelve una vez."""
    pin = f"{secrets.randbelow(10000):04d}"
    user.pin_hash = make_password(pin)
    user.pin_failed_attempts = 0
    user.pin_locked_until = None
    user.save(update_fields=["pin_hash", "pin_failed_attempts", "pin_locked_until"])
    return pin


def authenticate_by_access_token(token: str) -> User:
    """Autentica a un usuario mediante su link personal."""
    clean_token = (token or "").strip()
    user = (
        User.objects.filter(access_token=clean_token, is_active=True).first()
        if len(clean_token) >= 20
        else None
    )
    if not user:
        raise AuthenticationFailed("Este link no es válido o ya fue reemplazado. Pide uno nuevo a quien organiza.")
    return user


def authenticate_by_phone_and_pin(*, phone: str, pin: str) -> User:
    """
    Autentica con teléfono + PIN, bloqueando la cuenta por unos minutos tras
    varios intentos fallidos para impedir adivinar el PIN.
    """
    generic_error = "El teléfono o el PIN no son correctos."
    try:
        normalized_phone = normalize_chilean_phone(phone)
    except ValidationError:
        raise AuthenticationFailed(generic_error)

    # El bloque atómico solo registra el resultado; las excepciones se lanzan fuera
    # para que el contador de intentos fallidos no se revierta.
    with transaction.atomic():
        user = (
            User.objects.select_for_update()
            .filter(phone=normalized_phone, is_active=True)
            .first()
        )
        if not user or not user.pin_hash:
            outcome = "invalid"
        else:
            now = timezone.now()
            if user.pin_locked_until and user.pin_locked_until > now:
                outcome = "locked"
            elif not check_password(str(pin or "").strip(), user.pin_hash):
                outcome = "invalid"
                user.pin_failed_attempts += 1
                if user.pin_failed_attempts >= PIN_MAX_FAILED_ATTEMPTS:
                    user.pin_locked_until = now + timedelta(minutes=PIN_LOCK_MINUTES)
                    user.pin_failed_attempts = 0
                user.save(update_fields=["pin_failed_attempts", "pin_locked_until"])
            else:
                outcome = "ok"
                if user.pin_failed_attempts or user.pin_locked_until:
                    user.pin_failed_attempts = 0
                    user.pin_locked_until = None
                    user.save(update_fields=["pin_failed_attempts", "pin_locked_until"])

    if outcome == "locked":
        raise Throttled(
            detail="Hubo demasiados intentos. Espera unos minutos y vuelve a intentarlo."
        )
    if outcome == "invalid":
        raise AuthenticationFailed(generic_error)
    return user
