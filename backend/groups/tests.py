"""Pruebas unitarias para el algoritmo de sorteo, autenticación por cookies y protección IDOR."""
from datetime import date, timedelta

from django.test import TestCase
from rest_framework.exceptions import NotFound, PermissionDenied

from groups.models import ExchangeGroup, ExclusionRule, GroupMembership, SecretSantaMatch
from groups.selectors import get_authorized_member_gift_profile
from groups.services.draw_service import (
    ImpossibleDrawException,
    execute_secret_santa_draw,
)
from groups.services.group_service import create_exchange_group
from users.services import register_user


class SecretSantaDrawAndSecurityTests(TestCase):
    """Suite de pruebas para verificar el sorteo Hamiltoniano/Backtracking y reglas anti-IDOR."""

    def setUp(self):
        self.users = [
            register_user(
                email=f"participante{i}@navidad.cl",
                name=f"Participante {i}",
                password="PasswordNavidad123!",
            )
            for i in range(1, 5)
        ]
        self.group = create_exchange_group(
            creator=self.users[0],
            group_data={
                "name": "Navidad Familia Aguilar",
                "description": "Intercambio familiar junto al árbol",
                "exchange_type": ExchangeGroup.EXCHANGE_TYPE_SECRET_SANTA,
                "event_date": date.today() + timedelta(days=30),
                "budget_min": 15000,
                "budget_max": 30000,
                "requires_approval": False,
            },
        )
        for u in self.users[1:]:
            GroupMembership.objects.create(
                group=self.group,
                user=u,
                role=GroupMembership.ROLE_MEMBER,
                status=GroupMembership.STATUS_APPROVED,
            )

    def test_hamiltonian_draw_without_exclusions(self):
        """Verifica que el sorteo sin exclusiones genere un ciclo válido sin auto-asignación ni 2-ciclos."""
        matches = execute_secret_santa_draw(group_id=self.group.id)
        self.assertEqual(len(matches), 4)
        self.group.refresh_from_db()
        self.assertEqual(self.group.status, ExchangeGroup.STATUS_DRAWN)

        pair_map = {m.giver_id: m.receiver_id for m in matches}
        for giver_id, receiver_id in pair_map.items():
            self.assertNotEqual(giver_id, receiver_id)
            self.assertNotEqual(pair_map[receiver_id], giver_id)

    def test_impossible_draw_raises_controlled_exception(self):
        """Verifica que reglas de exclusión imposibles lancen ImpossibleDrawException."""
        for target in self.users[1:]:
            ExclusionRule.objects.create(
                group=self.group,
                giver=self.users[0],
                excluded_receiver=target,
            )

        with self.assertRaises(ImpossibleDrawException):
            execute_secret_santa_draw(group_id=self.group.id)

    def test_can_view_gift_profile_idor_protection(self):
        """Verifica los 4 pasos de protección IDOR en modo SECRET_SANTA."""
        execute_secret_santa_draw(group_id=self.group.id)
        match = SecretSantaMatch.objects.get(group=self.group, giver=self.users[0])

        # 1. Siempre puede ver su propia ficha
        own_profile = get_authorized_member_gift_profile(
            group_id=self.group.id,
            request_user=self.users[0],
            target_user_public_id=self.users[0].public_id,
        )
        self.assertEqual(own_profile.id, self.users[0].id)

        # 2. Puede ver la ficha de la persona que le tocó en el sorteo
        assigned_profile = get_authorized_member_gift_profile(
            group_id=self.group.id,
            request_user=self.users[0],
            target_user_public_id=match.receiver.public_id,
        )
        self.assertEqual(assigned_profile.id, match.receiver_id)

        # 3. No puede ver la ficha de otro integrante que no le haya tocado (ni siquiera siendo Admin)
        other_user = next(
            u for u in self.users[1:] if u.id != match.receiver_id
        )
        with self.assertRaises(PermissionDenied):
            get_authorized_member_gift_profile(
                group_id=self.group.id,
                request_user=self.users[0],
                target_user_public_id=other_user.public_id,
            )

        # 4. Usuario externo al grupo recibe 404 Not Found
        outsider = register_user(
            email="externo@navidad.cl",
            name="Externo",
            password="PasswordNavidad123!",
        )
        with self.assertRaises(NotFound):
            get_authorized_member_gift_profile(
                group_id=self.group.id,
                request_user=outsider,
                target_user_public_id=self.users[0].public_id,
            )

