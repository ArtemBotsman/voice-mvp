from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from recognition.models import VoiceRecord
from users.models import UserProfile

User = get_user_model()


class MVPSmokeTests(TestCase):
    def setUp(self) -> None:
        self.operator = User.objects.create_user(username="operator", password="pass12345")
        self.blocked_user = User.objects.create_user(username="blocked", password="pass12345")
        blocked_profile = UserProfile.objects.get(user=self.blocked_user)
        blocked_profile.is_blocked = True
        blocked_profile.save(update_fields=["is_blocked", "updated_at"])

        self.record = VoiceRecord.objects.create(
            user=self.operator,
            audio_file="audio/test.wav",
            recognized_text="начать обработку 12345678",
            normalized_text="начать обработку 12345678",
            extracted_command=VoiceRecord.CommandChoices.START_PROCESSING,
            extracted_identifier="12345678",
            status=VoiceRecord.StatusChoices.NEW,
            is_confirmed=False,
        )

    def _detail_payload(self, action: str) -> dict:
        return {
            "recognized_text": "начать обработку AB12CD34",
            "normalized_text": "начать обработку ab12cd34",
            "extracted_command": VoiceRecord.CommandChoices.START_PROCESSING,
            "extracted_identifier": "AB12CD34",
            "comment": "smoke test",
            "action": action,
        }

    def test_login_works_for_active_user(self):
        response = self.client.post(
            reverse("users:login"),
            {"username": "operator", "password": "pass12345"},
        )
        self.assertRedirects(response, reverse("recognition:main"))

    def test_blocked_user_cannot_access_protected_pages(self):
        self.client.login(username="blocked", password="pass12345")

        response_main = self.client.get(reverse("recognition:main"))
        response_history = self.client.get(reverse("history:list"))

        self.assertEqual(response_main.status_code, 403)
        self.assertEqual(response_history.status_code, 403)

    def test_upload_endpoint_requires_authentication(self):
        response = self.client.post(reverse("recognition:upload"))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("users:login"), response.url)

    def test_history_pages_require_authentication(self):
        list_response = self.client.get(reverse("history:list"))
        detail_response = self.client.get(reverse("history:detail", kwargs={"record_id": self.record.id}))

        self.assertEqual(list_response.status_code, 302)
        self.assertEqual(detail_response.status_code, 302)
        self.assertIn(reverse("users:login"), list_response.url)
        self.assertIn(reverse("users:login"), detail_response.url)

    def test_correction_save_sets_status_corrected(self):
        self.client.login(username="operator", password="pass12345")
        self.client.post(
            reverse("history:detail", kwargs={"record_id": self.record.id}),
            data=self._detail_payload(action="save"),
        )
        self.record.refresh_from_db()

        self.assertEqual(self.record.status, VoiceRecord.StatusChoices.CORRECTED)
        self.assertFalse(self.record.is_confirmed)

    def test_confirmation_sets_status_confirmed_and_flag(self):
        self.client.login(username="operator", password="pass12345")
        self.client.post(
            reverse("history:detail", kwargs={"record_id": self.record.id}),
            data=self._detail_payload(action="confirm"),
        )
        self.record.refresh_from_db()

        self.assertEqual(self.record.status, VoiceRecord.StatusChoices.CONFIRMED)
        self.assertTrue(self.record.is_confirmed)
