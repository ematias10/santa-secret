"""Selectores de consulta optimizada para usuarios."""
import uuid

from django.shortcuts import get_object_or_404

from users.models import User


def get_user_by_public_id(*, public_id: uuid.UUID) -> User:
    """Obtiene un usuario a partir de su UUID público o lanza 404."""
    return get_object_or_404(User, public_id=public_id)

