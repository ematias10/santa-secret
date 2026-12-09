"""Pruebas de familiares gestionados, ingreso por link/PIN y envío por WhatsApp."""
from datetime import date, timedelta

from django.core.cache import cache
from django.test import TestCase
from rest_framework.test import APIClient

from groups.models import ExchangeGroup, GroupMembership, SecretSantaMatch
from groups.services.draw_service import execute_secret_santa_draw
from groups.services.group_service import create_exchange_group
from users.models import User
from users.services import normalize_chilean_phone, register_user, reset_user_pin


class FamilyMembersTests(TestCase):
    """Flujo completo: registro masivo, sorteo, WhatsApp e ingreso de familiares."""

    def setUp(self):
        cache.clear()
        self.admin = register_user(
            email="admin@navidad.cl", name="Admin", password="PasswordNavidad123!"
        )
        self.group = create_exchange_group(
            creator=self.admin,
            group_data={
                "name": "Familia Pérez",
                "exchange_type": ExchangeGroup.EXCHANGE_TYPE_SECRET_SANTA,
                "event_date": date.today() + timedelta(days=20),
                "budget_min": 10000,
                "budget_max": 20000,
            },
        )
        self.client = APIClient()
        self.client.force_authenticate(self.admin)
        self.base = f"/api/v1/groups/{self.group.id}"

    def _bulk(self, members):
        return self.client.post(f"{self.base}/members/bulk/", {"members": members}, format="json")

    def _add_family(self):
        return self._bulk(
            [
                {"first_name": "Rosa", "last_name": "Pérez", "phone": "9 1111 1111"},
                {"first_name": "Juan", "last_name": "Soto", "phone": "+56 9 2222 2222"},
                {"first_name": "Ana", "phone": "56933333333"},
            ]
        )

    def test_normalize_phone(self):
        self.assertEqual(normalize_chilean_phone("9 1234 5678"), "+56912345678")
        self.assertEqual(normalize_chilean_phone("+56 9 1234-5678"), "+56912345678")
        self.assertEqual(normalize_chilean_phone("12345678"), "+56912345678")

    def test_bulk_add_creates_managed_members(self):
        response = self._add_family()
        self.assertEqual(response.status_code, 201, response.data)
        self.assertEqual(len(response.data["members"]), 3)
        rosa = User.objects.get(phone="+56911111111")
        self.assertTrue(rosa.is_managed_member)
        self.assertIsNone(rosa.email)
        self.assertFalse(rosa.has_usable_password())
        self.assertEqual(
            GroupMembership.objects.filter(group=self.group, status="APPROVED").count(), 4
        )

    def test_bulk_add_rejects_duplicate_and_invalid_phones(self):
        response = self._bulk(
            [
                {"first_name": "A", "phone": "911111111"},
                {"first_name": "B", "phone": "9 1111 1111"},
            ]
        )
        self.assertEqual(response.status_code, 400)
        self.assertEqual(User.objects.filter(phone="+56911111111").count(), 0)

        self.assertEqual(self._add_family().status_code, 201)
        again = self._bulk([{"first_name": "Rosa", "phone": "911111111"}])
        self.assertEqual(again.status_code, 400)

        invalid = self._bulk([{"first_name": "X", "phone": "12345"}])
        self.assertEqual(invalid.status_code, 400)

    def test_non_admin_cannot_bulk_add(self):
        self._add_family()
        member = User.objects.get(phone="+56911111111")
        client = APIClient()
        client.force_authenticate(member)
        response = client.post(
            f"{self.base}/members/bulk/",
            {"members": [{"first_name": "Z", "phone": "944444444"}]},
            format="json",
        )
        self.assertEqual(response.status_code, 403)

    def test_edit_and_delete_member(self):
        self._add_family()
        rosa = User.objects.get(phone="+56911111111")
        url = f"{self.base}/members/{rosa.public_id}/"
        response = self.client.patch(url, {"first_name": "Rosita", "phone": "955555555"}, format="json")
        self.assertEqual(response.status_code, 200, response.data)
        rosa.refresh_from_db()
        self.assertEqual(rosa.first_name, "Rosita")
        self.assertEqual(rosa.phone, "+56955555555")
        self.assertEqual(self.client.delete(url).status_code, 204)
        self.assertFalse(User.objects.filter(id=rosa.id).exists())

    def test_whatsapp_messages_magic_link_and_pin_login(self):
        self._add_family()
        self.assertEqual(
            self.client.get(f"{self.base}/whatsapp-messages/").status_code, 400
        )
        execute_secret_santa_draw(group_id=self.group.id)
        response = self.client.get(f"{self.base}/whatsapp-messages/")
        self.assertEqual(response.status_code, 200)
        rosa_item = next(m for m in response.data["members"] if m["phone"] == "+56911111111")
        self.assertTrue(rosa_item["whatsapp_url"].startswith("https://wa.me/56911111111?text="))
        self.assertRegex(rosa_item["pin"], r"^\d{4}$")
        rosa = User.objects.get(phone="+56911111111")
        self.assertIn(f"/s/{rosa.access_token}", rosa_item["message"])

        sent = self.client.post(f"{self.base}/whatsapp-messages/{rosa.public_id}/sent/")
        self.assertEqual(sent.status_code, 200)
        self.assertIsNotNone(sent.data["whatsapp_sent_at"])

        anon = APIClient()
        magic = anon.get(f"/api/v1/auth/magic/{rosa.access_token}/")
        self.assertEqual(magic.status_code, 200)
        self.assertIn("access_token", magic.cookies)
        self.assertTrue(magic.cookies["access_token"]["httponly"])
        self.assertNotIn("access", magic.data)

        bad = APIClient().get("/api/v1/auth/magic/token-invalido-que-no-existe-123/")
        self.assertEqual(bad.status_code, 401)

        pin_login = APIClient().post(
            "/api/v1/auth/phone-login/",
            {"phone": "9 1111 1111", "pin": rosa_item["pin"]},
            format="json",
        )
        self.assertEqual(pin_login.status_code, 200, pin_login.data)
        self.assertIn("access_token", pin_login.cookies)

    def test_pin_login_lockout_after_failed_attempts(self):
        self._add_family()
        rosa = User.objects.get(phone="+56911111111")
        pin = reset_user_pin(rosa)
        wrong = "0000" if pin != "0000" else "1111"
        client = APIClient()
        for _ in range(5):
            r = client.post("/api/v1/auth/phone-login/", {"phone": "911111111", "pin": wrong}, format="json")
            self.assertEqual(r.status_code, 401)
        locked = client.post("/api/v1/auth/phone-login/", {"phone": "911111111", "pin": pin}, format="json")
        self.assertEqual(locked.status_code, 429)

    def test_phone_login_ip_throttle(self):
        client = APIClient()
        codes = [
            client.post("/api/v1/auth/phone-login/", {"phone": "9000000%02d" % i, "pin": "1234"}, format="json").status_code
            for i in range(12)
        ]
        self.assertIn(429, codes)

    def test_member_only_sees_own_assignment(self):
        self._add_family()
        execute_secret_santa_draw(group_id=self.group.id)
        rosa = User.objects.get(phone="+56911111111")
        client = APIClient()
        client.force_authenticate(rosa)

        mine = client.get("/api/v1/users/me/assignments/")
        self.assertEqual(mine.status_code, 200)
        own_match = SecretSantaMatch.objects.get(group=self.group, giver=rosa)
        self.assertEqual(mine.data[0]["receiver"]["public_id"], str(own_match.receiver.public_id))

        other = SecretSantaMatch.objects.exclude(giver=rosa).exclude(receiver=own_match.receiver).exclude(receiver=rosa).first()
        forbidden = client.get(f"{self.base}/members/{other.receiver.public_id}/profile/")
        self.assertEqual(forbidden.status_code, 403)
        self.assertEqual(client.get(f"{self.base}/whatsapp-messages/").status_code, 403)

        detail = client.get(f"{self.base}/")
        self.assertTrue(all(m["admin_info"] is None for m in detail.data["members"]))
