"""Serializadores para autenticación y fichas de regalo de usuarios."""
from django.contrib.auth import authenticate
from rest_framework import serializers

from users.models import User


class RegisterSerializer(serializers.Serializer):
    """Serializador de entrada para el registro de nuevos usuarios."""

    email = serializers.EmailField(
        error_messages={
            "required": "El correo electrónico es obligatorio.",
            "invalid": "Ingresa un correo electrónico válido.",
        }
    )
    name = serializers.CharField(
        max_length=150,
        error_messages={"required": "El nombre es obligatorio."},
    )
    password = serializers.CharField(
        min_length=6,
        write_only=True,
        error_messages={
            "required": "La contraseña es obligatoria.",
            "min_length": "La contraseña debe tener al menos 6 caracteres.",
        },
    )
    avatar_seed = serializers.CharField(
        max_length=50,
        required=False,
        allow_blank=True,
        default="",
    )


class LoginSerializer(serializers.Serializer):
    """Serializador para validar credenciales de inicio de sesión por email."""

    email = serializers.EmailField(
        error_messages={
            "required": "Ingresa tu correo electrónico.",
            "invalid": "El formato del correo electrónico no es válido.",
        }
    )
    password = serializers.CharField(
        write_only=True,
        error_messages={"required": "Ingresa tu contraseña."},
    )

    def validate(self, attrs):
        """Autentica al usuario utilizando su correo electrónico y contraseña."""
        email = attrs.get("email", "").strip().lower()
        password = attrs.get("password", "")
        user = authenticate(
            request=self.context.get("request"),
            username=email,
            password=password,
        )
        if not user:
            raise serializers.ValidationError(
                "Credenciales incorrectas. Verifica tu correo y contraseña."
            )
        if not user.is_active:
            raise serializers.ValidationError("Esta cuenta se encuentra desactivada.")
        attrs["user"] = user
        return attrs


class UserBasicSummarySerializer(serializers.ModelSerializer):
    """Resumen público mínimo de un usuario dentro de un grupo (sin exponer ID interno)."""

    name = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = (
            "public_id",
            "name",
            "avatar_seed",
            "is_profile_complete",
        )
        read_only_fields = fields

    def get_name(self, obj: User) -> str:
        """Devuelve el nombre visible del participante."""
        return obj.first_name.strip() or (obj.email or "").split("@")[0]


class UserGiftProfileSerializer(serializers.ModelSerializer):
    """Serializador completo de la ficha de regalo y tallas de un usuario."""

    name = serializers.CharField(source="first_name", required=False)

    class Meta:
        model = User
        fields = (
            "public_id",
            "email",
            "name",
            "last_name",
            "avatar_seed",
            "shirt_size",
            "pants_size",
            "shoe_size",
            "favorite_colors",
            "interests_and_hobbies",
            "dislikes_and_allergies",
            "wishlist_notes",
            "is_profile_complete",
            "is_managed_member",
        )
        read_only_fields = (
            "public_id",
            "email",
            "is_profile_complete",
            "is_managed_member",
        )


class PhoneLoginSerializer(serializers.Serializer):
    """Entrada para el ingreso con teléfono + PIN de 4 dígitos."""

    phone = serializers.CharField(
        max_length=30,
        error_messages={"required": "Escribe tu número de teléfono."},
    )
    pin = serializers.RegexField(
        r"^\d{4}$",
        error_messages={
            "required": "Escribe tu PIN de 4 números.",
            "invalid": "El PIN tiene 4 números.",
        },
    )

