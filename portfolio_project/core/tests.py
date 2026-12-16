import shutil
import tempfile

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase, override_settings
from django.urls import reverse

from contact.models import ContactMessage
from core.models import Profile, Skill
from projects.models import Project

TMP_MEDIA = tempfile.mkdtemp()
SECTION_IDS = [
    "home", "about", "skills", "education", "experience", "projects",
    "services", "resume", "certifications", "achievements", "testimonials", "contact",
]


@override_settings(MEDIA_ROOT=TMP_MEDIA)
class PortfolioTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_demo", verbosity=0)

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(TMP_MEDIA, ignore_errors=True)

    def test_home_renders_every_section(self):
        response = self.client.get(reverse("core:home"))
        self.assertEqual(response.status_code, 200)
        for section in SECTION_IDS:
            self.assertContains(response, f'id="{section}"')

    def test_home_shows_database_content(self):
        response = self.client.get(reverse("core:home"))
        for text in ["Personal Portfolio Website", "Student Management System", "Online Job Portal",
                     "Python", "Django", "REST API", "Download Resume"]:
            self.assertContains(response, text)

    def test_every_navbar_anchor_has_a_matching_section(self):
        response = self.client.get(reverse("core:home"))
        for section in SECTION_IDS:
            self.assertContains(response, f"#{section}")

    def test_seed_is_idempotent(self):
        before = (Skill.objects.count(), Project.objects.count(), Profile.objects.count())
        call_command("seed_demo", verbosity=0)
        self.assertEqual(before, (Skill.objects.count(), Project.objects.count(), Profile.objects.count()))

    def test_unpublished_project_is_hidden(self):
        Project.objects.filter(title="Online Job Portal").update(is_published=False)
        response = self.client.get(reverse("core:home"))
        self.assertNotContains(response, "Online Job Portal")

    def test_resume_download(self):
        response = self.client.get(reverse("core:resume_download"))
        self.assertEqual(response.status_code, 200)
        self.assertIn("attachment", response["Content-Disposition"])
        self.assertEqual(response["Content-Type"], "application/pdf")
        body = b"".join(response.streaming_content)
        self.assertTrue(body.startswith(b"%PDF"))

    def test_resume_404_when_not_uploaded(self):
        Profile.objects.update(resume="")
        self.assertEqual(self.client.get(reverse("core:resume_download")).status_code, 404)
        self.assertNotContains(self.client.get(reverse("core:home")), "resume/download")

    def test_home_works_with_empty_database(self):
        call_command("seed_demo", "--reset", verbosity=0)
        Profile.objects.all().delete()
        Skill.objects.all().delete()
        Project.objects.all().delete()
        response = self.client.get(reverse("core:home"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Your Name")

    def test_custom_404_page(self):
        response = self.client.get("/does-not-exist/")
        self.assertEqual(response.status_code, 404)
        self.assertContains(response, "Page not found", status_code=404)

    def test_typing_data_is_json(self):
        response = self.client.get(reverse("core:home"))
        self.assertContains(response, 'id="typing-data"')
        self.assertContains(response, "Python Full Stack Developer")

    def test_admin_pages_load(self):
        get_user_model().objects.create_superuser("admin", "a@example.com", "pass12345!")
        self.client.login(username="admin", password="pass12345!")
        names = [
            "core_profile", "core_skill", "core_education", "core_experience", "core_service",
            "core_certification", "core_achievement", "core_testimonial",
            "projects_project", "contact_contactmessage",
        ]
        for name in names:
            with self.subTest(model=name):
                self.assertEqual(self.client.get(reverse(f"admin:{name}_changelist")).status_code, 200)
        profile = Profile.objects.first()
        self.assertEqual(self.client.get(reverse("admin:core_profile_change", args=[profile.pk])).status_code, 200)
        self.assertEqual(self.client.get(reverse("admin:projects_project_add")).status_code, 200)

    def test_only_one_profile_can_be_added_in_admin(self):
        get_user_model().objects.create_superuser("admin", "a@example.com", "pass12345!")
        self.client.login(username="admin", password="pass12345!")
        self.assertEqual(self.client.get(reverse("admin:core_profile_add")).status_code, 403)

    def test_admin_can_read_contact_message(self):
        message = ContactMessage.objects.create(name="Ann", email="ann@example.com", subject="Hi", message="Hello there friend")
        get_user_model().objects.create_superuser("admin", "a@example.com", "pass12345!")
        self.client.login(username="admin", password="pass12345!")
        response = self.client.get(reverse("admin:contact_contactmessage_change", args=[message.pk]))
        self.assertContains(response, "Hello there friend")
