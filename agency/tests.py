import json
from urllib.error import HTTPError
from smtplib import SMTPException
from unittest.mock import patch

from django.core import mail
from django.test import TestCase, override_settings
from django.urls import reverse

from .models import ContactMessage


class PublicPageTests(TestCase):
    def test_public_pages_render(self):
        for name in (
            "home", "services", "work", "about", "contact", "success",
            "web-development", "app-development", "online-it-training", "digital-services",
        ):
            with self.subTest(name=name):
                self.assertEqual(self.client.get(reverse(name)).status_code, 200)


@override_settings(BREVO_API_KEY="", EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend",
                   CONTACT_EMAIL="studio@example.com")
class ContactTests(TestCase):
    inquiry = {
        "name": "Test Visitor", "email": "visitor@example.com", "phone_number": "12345",
        "project_type": "Website", "message": "I would like a landing page.",
    }

    def test_invalid_email_preserves_input_and_displays_error(self):
        response = self.client.post(reverse("contact"), {**self.inquiry, "email": "invalid"})
        self.assertContains(response, "Test Visitor")
        self.assertContains(response, response.context["form"]["email"].errors[0])
        self.assertFalse(ContactMessage.objects.exists())
        self.assertFalse(mail.outbox)

    def test_submission_saves_and_notifies(self):
        response = self.client.post(reverse("contact"), self.inquiry)
        self.assertRedirects(response, reverse("success"))
        self.assertEqual(ContactMessage.objects.get().email, self.inquiry["email"])
        self.assertEqual(mail.outbox[0].to, ["studio@example.com"])
        self.assertEqual(mail.outbox[0].reply_to, [self.inquiry["email"]])

    @patch("agency.views.EmailMessage.send", side_effect=SMTPException)
    def test_mail_failure_still_confirms_saved_inquiry(self, send):
        with self.assertLogs("agency.views", level="ERROR"):
            response = self.client.post(reverse("contact"), self.inquiry)
        self.assertRedirects(response, reverse("success"))
        self.assertEqual(ContactMessage.objects.count(), 1)

    @override_settings(BREVO_API_KEY="test-key", DEFAULT_FROM_EMAIL="sender@example.com")
    @patch("agency.views.urlopen")
    def test_https_notification(self, open_url):
        response = self.client.post(reverse("contact"), self.inquiry)
        self.assertRedirects(response, reverse("success"))
        request = open_url.call_args.args[0]
        self.assertEqual(request.full_url, "https://api.brevo.com/v3/smtp/email")
        self.assertEqual(request.get_header("Api-key"), "test-key")
        payload = json.loads(request.data)
        self.assertEqual(payload["sender"]["email"], "sender@example.com")
        self.assertEqual(payload["to"], [{"email": "studio@example.com"}])
        self.assertEqual(payload["replyTo"]["email"], self.inquiry["email"])
        self.assertIn(self.inquiry["message"], payload["textContent"])

    @override_settings(BREVO_API_KEY="test-key")
    @patch("agency.views.urlopen")
    def test_provider_rejection_preserves_inquiry(self, open_url):
        open_url.side_effect = HTTPError("https://api.brevo.com", 401, "Unauthorized", {}, None)
        with self.assertLogs("agency.views", level="ERROR") as logs:
            response = self.client.post(reverse("contact"), self.inquiry)
        self.assertIn("HTTP 401", logs.output[0])
        self.assertRedirects(response, reverse("success"))
        self.assertEqual(ContactMessage.objects.count(), 1)
