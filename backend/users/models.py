"""Modelos de base de datos para usuarios y fichas de regalo."""
import uuid

from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models


class UserManager(BaseUserManager):
    """Administrador personalizado de usuarios donde el email es el identificador único."""

    use_in_migrations = True

    def _create_user(self, email: str, password: str | None, **extra_fields):
        """Crea y guarda un usuario con el email y contraseña proporcionados."""
        if not email:
            raise ValueError("El correo electrónico es obligatorio.")
        normalized_email = self.normalize_email(email).lower()
        if not extra_fields.get("username"):
            extra_fields["username"] = f"user_{uuid.uuid4().hex[:12]}"
        user = self.model(email=normalized_email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_user(self, email: str, password: str | None = None, **extra_fields):
        """Crea un usuario estándar."""
        extra_fields.setdefault("is_staff", False)
        extra_fields.setdefault("is_superuser", False)
        return self._create_user(email, password, **extra_fields)

    def create_superuser(self, email: str, password: str, **extra_fields):
        """Crea un superusuario para el panel administrativo."""
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)

        if extra_fields.get("is_staff") is not True:
            raise ValueError("El superusuario debe tener is_staff=True.")
        if extra_fields.get("is_superuser") is not True:
            raise ValueError("El superusuario debe tener is_superuser=True.")

        return self._create_user(email, password, **extra_fields)


class User(AbstractUser):
    """Modelo de usuario extendido con ficha de tallas y preferencias de regalo."""

    GIFT_PROFILE_FIELDS = (
        "shirt_size",
        "pants_size",
        "shoe_size",
        "favorite_colors",
        "interests_and_hobbies",
        "dislikes_and_allergies",
        "wishlist_notes",
    )

    public_id = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        editable=False,
        db_index=True,
        verbose_name="ID Público",
    )
    email = models.EmailField(
        unique=True,
        null=True,
        blank=True,
        verbose_name="Correo electrónico",
    )
    phone = models.CharField(
        max_length=16,
        unique=True,
        null=True,
        blank=True,
        verbose_name="Teléfono (+569XXXXXXXX)",
    )
    is_managed_member = models.BooleanField(
        default=False,
        verbose_name="Miembro gestionado por un administrador",
    )
    access_token = models.CharField(
        max_length=64,
        unique=True,
        null=True,
        blank=True,
        verbose_name="Token de acceso por link personal",
    )
    pin_hash = models.CharField(
        max_length=128,
        blank=True,
        default="",
        verbose_name="Hash del PIN de respaldo",
    )
    pin_failed_attempts = models.PositiveSmallIntegerField(
        default=0,
        verbose_name="Intentos fallidos de PIN",
    )
    pin_locked_until = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name="PIN bloqueado hasta",
    )
    avatar_seed = models.CharField(
        max_length=50,
        blank=True,
        default="",
        verbose_name="Semilla de avatar",
    )

    # Datos de Perfil de Regalo (Opcionales en el registro, editables después)
    shirt_size = models.CharField(
        max_length=10,
        blank=True,
        default="",
        verbose_name="Talla de polera/camisa",
    )
    pants_size = models.CharField(
        max_length=10,
        blank=True,
        default="",
        verbose_name="Talla de pantalón",
    )
    shoe_size = models.CharField(
        max_length=10,
        blank=True,
        default="",
        verbose_name="Talla de calzado",
    )
    favorite_colors = models.CharField(
        max_length=150,
        blank=True,
        default="",
        verbose_name="Colores favoritos",
    )
    interests_and_hobbies = models.TextField(
        blank=True,
        default="",
        verbose_name="Intereses y hobbies",
    )
    dislikes_and_allergies = models.TextField(
        blank=True,
        default="",
        verbose_name="Alergias o qué NO regalar",
    )
    wishlist_notes = models.TextField(
        blank=True,
        default="",
        verbose_name="Mi cartita / Lista de deseos",
    )
    is_profile_complete = models.BooleanField(
        default=False,
        verbose_name="Ficha de regalo completa",
    )

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["first_name"]

    objects = UserManager()

    class Meta:
        verbose_name = "Usuario"
        verbose_name_plural = "Usuarios"
        ordering = ["-date_joined"]

    def __str__(self) -> str:
        """Representación legible del usuario."""
        contact = self.email or self.phone or "sin contacto"
        display_name = self.first_name.strip() or contact
        return f"{display_name} ({contact})"

    @property
    def display_name(self) -> str:
        """Nombre visible del usuario, con respaldo en correo o teléfono."""
        full_name = f"{self.first_name.strip()} {self.last_name.strip()}".strip()
        if full_name:
            return full_name
        if self.email:
            return (self.email or "").split("@")[0]
        return self.phone or "Participante"

    def calculate_is_profile_complete(self) -> bool:
        """Verifica si el usuario completó al menos 3 campos de su ficha de regalo."""
        filled_count = sum(
            1
            for field_name in self.GIFT_PROFILE_FIELDS
            if str(getattr(self, field_name, "")).strip()
        )
        return filled_count >= 3

    def save(self, *args, **kwargs):
        """Calcula automáticamente el estado de completitud de la ficha y semilla de avatar al guardar."""
        if not self.avatar_seed:
            self.avatar_seed = str(self.public_id)[:12]
        if not self.username:
            self.username = f"user_{uuid.uuid4().hex[:12]}"
        if self.email == "":
            self.email = None
        if self.phone == "":
            self.phone = None
        self.is_profile_complete = self.calculate_is_profile_complete()
        super().save(*args, **kwargs)

