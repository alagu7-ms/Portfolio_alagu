from django.core.validators import FileExtensionValidator, MaxValueValidator
from django.db import models


def split_csv(value):
    """'a, b ,c' -> ['a', 'b', 'c'] (ignores empty items)."""
    return [item.strip() for item in (value or "").split(",") if item.strip()]


class OrderedModel(models.Model):
    """Abstract base: lets you control display order from the admin."""

    order = models.PositiveIntegerField(default=0, help_text="Lower numbers appear first.")

    class Meta:
        abstract = True
        ordering = ["order", "id"]


class Profile(models.Model):
    """Your personal details. Only one record is needed (edit it in the admin)."""

    name = models.CharField(max_length=100, default="Your Name")
    role = models.CharField(max_length=150, default="Python Full Stack Developer")
    typing_roles = models.CharField(
        max_length=300,
        blank=True,
        default="Django Developer, Backend Engineer, Problem Solver",
        help_text="Comma-separated extra titles for the typing animation (after your main role).",
    )
    intro = models.TextField(
        default=(
            "I build fast, secure and beautiful web applications with Python, Django "
            "and modern frontend technologies, turning ideas into clean, scalable products."
        ),
        help_text="Short introduction shown in the hero section.",
    )
    profile_image = models.ImageField(upload_to="profile/", blank=True)
    about_image = models.ImageField(
        upload_to="profile/", blank=True, help_text="Optional. Falls back to the profile image."
    )

    # About section
    about_text = models.TextField(
        default=(
            "I am a passionate Python Full Stack Developer who enjoys designing and building "
            "complete web solutions, from database design and REST APIs to polished, responsive "
            "user interfaces."
        )
    )
    career_objective = models.TextField(
        default=(
            "To work with a forward-thinking team where I can apply my Python and Django skills "
            "to build impactful products while continuously learning and growing as an engineer."
        )
    )
    personal_summary = models.TextField(
        default=(
            "Detail-oriented, curious and a quick learner. I care about clean code, good user "
            "experience and delivering projects on time."
        )
    )
    technical_interests = models.CharField(
        max_length=300,
        default="Web Development, REST APIs, Database Design, Cloud Deployment, Clean Code",
        help_text="Comma-separated list.",
    )
    experience_label = models.CharField(
        max_length=50, default="Fresher", help_text='Shown in About, e.g. "Fresher" or "2+ Years".'
    )

    resume = models.FileField(
        upload_to="resume/",
        blank=True,
        validators=[FileExtensionValidator(["pdf"])],
        help_text="Upload your resume as a PDF.",
    )

    # Contact + social
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=30, blank=True)
    location = models.CharField(max_length=120, blank=True)
    github_url = models.URLField(blank=True)
    linkedin_url = models.URLField(blank=True)
    instagram_url = models.URLField(blank=True)

    def __str__(self):
        return self.name

    @property
    def typing_list(self):
        return [self.role] + split_csv(self.typing_roles)

    @property
    def interests_list(self):
        return split_csv(self.technical_interests)


class Skill(OrderedModel):
    CATEGORY_CHOICES = [
        ("backend", "Backend"),
        ("frontend", "Frontend"),
        ("database", "Database"),
        ("tools", "Tools"),
    ]

    name = models.CharField(max_length=60)
    icon = models.CharField(
        max_length=60,
        default="fa-solid fa-code",
        help_text='Font Awesome classes, e.g. "fa-brands fa-python". Browse: fontawesome.com/icons',
    )
    level = models.PositiveSmallIntegerField(default=80, validators=[MaxValueValidator(100)], help_text="0-100")
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default="backend")

    class Meta(OrderedModel.Meta):
        pass

    def __str__(self):
        return self.name


class Education(OrderedModel):
    degree = models.CharField(max_length=150)
    institution = models.CharField(max_length=200)
    period = models.CharField(max_length=50, help_text='e.g. "2021 - 2025"')
    grade = models.CharField(max_length=50, blank=True, help_text='Percentage or CGPA, e.g. "8.5 CGPA"')
    description = models.TextField(blank=True)

    class Meta(OrderedModel.Meta):
        verbose_name_plural = "education"

    def __str__(self):
        return f"{self.degree} - {self.institution}"


class Experience(OrderedModel):
    KIND_CHOICES = [
        ("work", "Work"),
        ("internship", "Internship"),
        ("freelance", "Freelance"),
    ]

    kind = models.CharField(max_length=20, choices=KIND_CHOICES, default="work")
    role = models.CharField(max_length=150)
    organization = models.CharField(max_length=200)
    period = models.CharField(max_length=60, help_text='e.g. "Jan 2025 - Present"')
    description = models.TextField(blank=True)

    class Meta(OrderedModel.Meta):
        pass

    def __str__(self):
        return f"{self.role} @ {self.organization}"


class Service(OrderedModel):
    title = models.CharField(max_length=100)
    description = models.TextField()
    icon = models.CharField(max_length=60, default="fa-solid fa-laptop-code", help_text="Font Awesome classes.")

    class Meta(OrderedModel.Meta):
        pass

    def __str__(self):
        return self.title


class Certification(OrderedModel):
    name = models.CharField(max_length=200)
    organization = models.CharField(max_length=150)
    completed_on = models.DateField()
    image = models.ImageField(upload_to="certificates/", blank=True, help_text="Certificate image (optional).")
    file = models.FileField(
        upload_to="certificates/",
        blank=True,
        validators=[FileExtensionValidator(["pdf"])],
        help_text="Certificate PDF (optional).",
    )
    credential_url = models.URLField(blank=True, help_text="Verification link (optional).")

    class Meta(OrderedModel.Meta):
        ordering = ["order", "-completed_on"]

    def __str__(self):
        return self.name

    @property
    def certificate_url(self):
        """Best link to show the certificate itself."""
        if self.file:
            return self.file.url
        if self.image:
            return self.image.url
        return ""


class Achievement(OrderedModel):
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    achieved_on = models.DateField(null=True, blank=True)
    icon = models.CharField(max_length=60, default="fa-solid fa-trophy", help_text="Font Awesome classes.")

    class Meta(OrderedModel.Meta):
        pass

    def __str__(self):
        return self.title


class Testimonial(OrderedModel):
    name = models.CharField(max_length=100)
    designation = models.CharField(max_length=150)
    feedback = models.TextField()
    photo = models.ImageField(upload_to="testimonials/", blank=True)
    rating = models.PositiveSmallIntegerField(default=5, help_text="1-5 stars")

    class Meta(OrderedModel.Meta):
        pass

    def __str__(self):
        return f"{self.name} ({self.designation})"

    @property
    def stars(self):
        return range(max(0, min(5, self.rating)))

    @property
    def initials(self):
        return "".join(part[0] for part in self.name.split()[:2]).upper()
