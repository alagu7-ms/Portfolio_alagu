from django.core import mail
from django.test import Client, TestCase, override_settings
from django.urls import reverse

from .models import ContactMessage

VALID = {
    "name": "Jane Doe",
    "email": "jane@example.com",
    "subject": "Project enquiry",
    "message": "Hello, I would like to discuss a project with you.",
    "website": "",
}


class ContactFormTests(TestCase):
    url = reverse("contact:submit")

    def test_valid_submission_is_saved_and_confirmed(self):
        response = self.client.post(self.url, VALID, follow=True)
        self.assertEqual(ContactMessage.objects.count(), 1)
        saved = ContactMessage.objects.get()
        self.assertEqual((saved.name, saved.email, saved.subject), ("Jane Doe", "jane@example.com", "Project enquiry"))
        self.assertFalse(saved.is_read)
        self.assertContains(response, "Your message has been sent")

    def test_redirects_to_contact_section(self):
        response = self.client.post(self.url, VALID)
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response["Location"], reverse("core:home") + "#contact")

    def test_empty_submission_is_rejected(self):
        response = self.client.post(self.url, {})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(ContactMessage.objects.count(), 0)
        self.assertContains(response, "This field is required")
        self.assertContains(response, "data-scroll-to-contact")

    def test_whitespace_only_is_rejected(self):
        data = {**VALID, "name": "   ", "message": "     "}
        self.client.post(self.url, data)
        self.assertEqual(ContactMessage.objects.count(), 0)

    def test_short_message_is_rejected(self):
        response = self.client.post(self.url, {**VALID, "message": "Hi"})
        self.assertEqual(ContactMessage.objects.count(), 0)
        self.assertContains(response, "too short")

    def test_invalid_email_is_rejected(self):
        response = self.client.post(self.url, {**VALID, "email": "not-an-email"})
        self.assertEqual(ContactMessage.objects.count(), 0)
        self.assertContains(response, "valid email")

    def test_form_keeps_entered_values_on_error(self):
        response = self.client.post(self.url, {**VALID, "email": "bad"})
        self.assertContains(response, "Jane Doe")
        self.assertContains(response, "is-invalid")

    def test_honeypot_blocks_bots(self):
        self.client.post(self.url, {**VALID, "website": "http://spam.example"})
        self.assertEqual(ContactMessage.objects.count(), 0)

    def test_get_redirects_home(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 302)

    def test_csrf_protection_is_enforced(self):
        client = Client(enforce_csrf_checks=True)
        self.assertEqual(client.post(self.url, VALID).status_code, 403)
        self.assertEqual(ContactMessage.objects.count(), 0)

    def test_home_form_contains_csrf_token(self):
        response = self.client.get(reverse("core:home"))
        self.assertContains(response, "csrfmiddlewaretoken")

    @override_settings(CONTACT_NOTIFY_EMAIL="owner@example.com", EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
    def test_optional_email_notification(self):
        self.client.post(self.url, VALID)
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ["owner@example.com"])
