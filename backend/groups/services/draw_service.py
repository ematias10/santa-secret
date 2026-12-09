"""Algoritmo de sorteo de Amigo Secreto (Ciclo Hamiltoniano + Backtracking MRV con secrets)."""
import secrets
import uuid

from django.db import transaction
from rest_framework.exceptions import ValidationError

from groups.models import (
    ExchangeGroup,
    ExclusionRule,
    GroupMembership,
    SecretSantaMatch,
)


class ImpossibleDrawException(ValidationError):
    """Excepción lanzada cuando las reglas de exclusión impiden cualquier sorteo válido."""

    def __init__(
        self,
        detail: str = (
            "Las reglas de exclusión configuradas hacen matemáticamente imposible "
            "el sorteo. Por favor, relaja alguna restricción."
        ),
    ):
        super().__init__({"detail": detail})


def _generate_hamiltonian_cycle(user_ids: list[int]) -> list[tuple[int, int]]:
    """
    Caso A: Genera un único ciclo cerrado aleatorio en O(N) cuando no hay exclusiones.
    Garantiza cero auto-asignaciones y cero sub-ciclos recíprocos de 2 personas si N >= 3.
    """
    rng = secrets.SystemRandom()
    shuffled = list(user_ids)
    rng.shuffle(shuffled)
    total = len(shuffled)
    return [(shuffled[i], shuffled[(i + 1) % total]) for i in range(total)]


def _solve_with_backtracking_mrv(
    user_ids: list[int],
    excluded_pairs: set[tuple[int, int]],
    avoid_reciprocal: bool = True,
) -> list[tuple[int, int]] | None:
    """
    Caso B: Resuelve el emparejamiento con reglas de exclusión usando Backtracking
    y heurística MRV (Minimum Remaining Values), barajando candidatos con secrets.
    """
    rng = secrets.SystemRandom()

    # Construir lista de candidatos válidos por cada participante
    valid_receivers: dict[int, list[int]] = {}
    for giver_id in user_ids:
        candidates = [
            receiver_id
            for receiver_id in user_ids
            if receiver_id != giver_id and (giver_id, receiver_id) not in excluded_pairs
        ]
        if not candidates:
            return None
        rng.shuffle(candidates)
        valid_receivers[giver_id] = candidates

    # Ordenar participantes por menor cantidad de opciones válidas (heurística MRV)
    ordered_givers = sorted(user_ids, key=lambda u: len(valid_receivers[u]))

    assignments: dict[int, int] = {}
    used_receivers: set[int] = set()

    def backtrack(idx: int) -> bool:
        if idx == len(ordered_givers):
            return True

        giver = ordered_givers[idx]
        candidates = list(valid_receivers[giver])
        rng.shuffle(candidates)

        for receiver in candidates:
            if receiver in used_receivers:
                continue
            # Evitar recíprocos directos (A <-> B) en grupos de 4 o más personas
            if avoid_reciprocal and assignments.get(receiver) == giver:
                continue

            assignments[giver] = receiver
            used_receivers.add(receiver)

            if backtrack(idx + 1):
                return True

            del assignments[giver]
            used_receivers.remove(receiver)

        return False

    if backtrack(0):
        return list(assignments.items())
    return None


@transaction.atomic
def execute_secret_santa_draw(*, group_id: uuid.UUID) -> list[SecretSantaMatch]:
    """
    Ejecuta el sorteo de Amigo Secreto de forma atómica bloqueando la fila del grupo
    para evitar condiciones de carrera por doble clic.
    """
    group = ExchangeGroup.objects.select_for_update().get(id=group_id)

    if group.exchange_type != ExchangeGroup.EXCHANGE_TYPE_SECRET_SANTA:
        raise ValidationError(
            {"detail": "El sorteo solo está disponible para grupos en modo Amigo Secreto."}
        )

    if group.status != ExchangeGroup.STATUS_OPEN:
        raise ValidationError(
            {"detail": "El sorteo ya fue realizado o el grupo se encuentra cerrado."}
        )

    approved_memberships = list(
        GroupMembership.objects.filter(
            group=group,
            status=GroupMembership.STATUS_APPROVED,
        ).select_related("user")
    )
    user_ids = [membership.user_id for membership in approved_memberships]

    if len(user_ids) < 3:
        raise ValidationError(
            {
                "detail": (
                    "Se requiere un mínimo de 3 participantes aprobados para realizar "
                    "el sorteo de Amigo Secreto con misterio."
                )
            }
        )

    exclusions = list(
        ExclusionRule.objects.filter(
            group=group,
            giver_id__in=user_ids,
            excluded_receiver_id__in=user_ids,
        ).values_list("giver_id", "excluded_receiver_id")
    )

    if not exclusions:
        pairs = _generate_hamiltonian_cycle(user_ids)
    else:
        excluded_set = set(exclusions)
        avoid_reciprocal = len(user_ids) >= 4
        pairs = _solve_with_backtracking_mrv(
            user_ids=user_ids,
            excluded_pairs=excluded_set,
            avoid_reciprocal=avoid_reciprocal,
        )
        # Si con N >= 4 las exclusiones obligan a un par recíproco como única salida matemática,
        # se intenta una segunda pasada permitiendo recíprocos antes de declarar imposible el sorteo.
        if pairs is None and avoid_reciprocal:
            pairs = _solve_with_backtracking_mrv(
                user_ids=user_ids,
                excluded_pairs=excluded_set,
                avoid_reciprocal=False,
            )
        if pairs is None:
            raise ImpossibleDrawException()

    SecretSantaMatch.objects.filter(group=group).delete()
    matches_to_create = [
        SecretSantaMatch(
            group=group,
            giver_id=giver_id,
            receiver_id=receiver_id,
        )
        for giver_id, receiver_id in pairs
    ]
    created_matches = SecretSantaMatch.objects.bulk_create(matches_to_create)

    group.status = ExchangeGroup.STATUS_DRAWN
    group.save(update_fields=["status"])

    return created_matches

