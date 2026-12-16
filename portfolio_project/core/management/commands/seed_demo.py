"""Fill the database with sample content so the site looks complete immediately.

    python manage.py seed_demo            # only fills empty tables
    python manage.py seed_demo --reset    # wipes portfolio content first

Everything can be edited or deleted afterwards in the Django admin.
"""
import datetime

from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from django.db import transaction

from core.models import (
    Achievement,
    Certification,
    Education,
    Experience,
    Profile,
    Service,
    Skill,
    Testimonial,
)
from projects.models import Project


def build_sample_pdf(title, lines):
    """Build a tiny valid one-page PDF (no external libraries needed)."""

    def esc(text):
        return text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")

    stream = ["BT", "/F1 24 Tf", "72 740 Td", f"({esc(title)}) Tj", "/F1 12 Tf", "0 -36 Td", "18 TL"]
    stream += [f"({esc(line)}) '" for line in lines]
    stream.append("ET")
    content = "\n".join(stream).encode("latin-1")

    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R "
        b"/Resources << /Font << /F1 5 0 R >> >> >>",
        b"<< /Length %d >>\nstream\n" % len(content) + content + b"\nendstream",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
    ]
    out = bytearray(b"%PDF-1.4\n")
    offsets = []
    for number, body in enumerate(objects, start=1):
        offsets.append(len(out))
        out += f"{number} 0 obj\n".encode() + body + b"\nendobj\n"
    xref_pos = len(out)
    out += f"xref\n0 {len(objects) + 1}\n".encode() + b"0000000000 65535 f \n"
    for offset in offsets:
        out += f"{offset:010d} 00000 n \n".encode()
    out += (
        f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref_pos}\n%%EOF\n".encode()
    )
    return bytes(out)


SKILLS = [
    ("Python", "fa-brands fa-python", 90, "backend"),
    ("Django", "fa-solid fa-layer-group", 85, "backend"),
    ("REST API", "fa-solid fa-plug", 80, "backend"),
    ("HTML5", "fa-brands fa-html5", 92, "frontend"),
    ("CSS3", "fa-brands fa-css3-alt", 88, "frontend"),
    ("JavaScript", "fa-brands fa-js", 78, "frontend"),
    ("Bootstrap", "fa-brands fa-bootstrap", 90, "frontend"),
    ("MySQL", "fa-solid fa-database", 80, "database"),
    ("SQLite", "fa-solid fa-hard-drive", 85, "database"),
    ("Git", "fa-brands fa-git-alt", 85, "tools"),
    ("GitHub", "fa-brands fa-github", 88, "tools"),
]

EDUCATION = [
    ("Bachelor of Engineering in Computer Science", "Your University Name", "2021 - 2025", "8.5 CGPA",
     "Core subjects: data structures, databases, operating systems and web technologies. Built several full stack projects."),
    ("Higher Secondary (12th) - Computer Science", "Your Higher Secondary School", "2019 - 2021", "92%",
     "Completed with distinction, with a focus on mathematics and computer science."),
    ("Secondary School (10th)", "Your High School", "2018 - 2019", "95%",
     "Developed a strong foundation in mathematics and science."),
]

EXPERIENCES = [
    ("internship", "Python Django Intern", "Your Company Name", "Jan 2025 - Jun 2025",
     "Developed and maintained Django modules, wrote REST APIs and fixed bugs while working with a senior engineering team."),
    ("freelance", "Freelance Web Developer", "Self-employed", "2024 - Present",
     "Built responsive websites and small business dashboards for local clients using Django and Bootstrap."),
    ("work", "Junior Software Developer", "Your Company Name", "Jul 2025 - Present",
     "Building backend features, optimising database queries and collaborating on code reviews using Git and GitHub."),
]

SERVICES = [
    ("Web Development", "Responsive, fast and SEO-friendly websites and web apps built with Django and Bootstrap.", "fa-solid fa-laptop-code"),
    ("Backend Development", "Secure REST APIs, authentication, business logic and third-party integrations in Python.", "fa-solid fa-server"),
    ("Database Management", "Schema design, migrations, query optimisation and data modelling for SQLite, MySQL and more.", "fa-solid fa-database"),
    ("Freelance Projects", "End-to-end delivery of custom projects, from requirement analysis to deployment and support.", "fa-solid fa-handshake"),
]

CERTIFICATIONS = [
    ("Python for Everybody", "Coursera", datetime.date(2024, 3, 15)),
    ("Django Web Framework", "Meta (Coursera)", datetime.date(2024, 8, 10)),
    ("Responsive Web Design", "freeCodeCamp", datetime.date(2023, 11, 5)),
]

ACHIEVEMENTS = [
    ("Best Project Award", "Won first place for the Student Management System at the college project expo.", datetime.date(2024, 4, 20), "fa-solid fa-trophy"),
    ("Hackathon Finalist", "Reached the finals of a 24-hour inter-college web development hackathon.", datetime.date(2024, 9, 14), "fa-solid fa-medal"),
    ("100+ Open Source Contributions", "Active GitHub contributor with a consistent coding streak.", None, "fa-brands fa-github"),
]

TESTIMONIALS = [
    ("Rahul Sharma", "Project Manager, Tech Solutions", "Delivered the project ahead of schedule with clean code and excellent communication. Highly recommended!", 5),
    ("Priya Nair", "Founder, Local Business Co.", "Our new website looks fantastic and loads fast. Very professional and easy to work with.", 5),
    ("Arun Kumar", "Senior Developer, Your Company", "A quick learner with strong Django fundamentals. A reliable teammate who writes maintainable code.", 5),
]

PROJECTS = [
    ("Personal Portfolio Website",
     "A premium, responsive developer portfolio with a dark glassmorphism theme, dynamic content managed from the Django admin and a working contact form.",
     "Python, Django, Bootstrap 5, JavaScript, SQLite", "https://github.com/", "https://example.com/"),
    ("Student Management System",
     "A complete CRUD application to manage students, courses, attendance and results, with role-based access for admins and teachers.",
     "Python, Django, MySQL, Bootstrap", "https://github.com/", ""),
    ("Online Job Portal",
     "A job board where companies post openings and candidates search, filter and apply, including resume upload and application tracking.",
     "Python, Django, REST API, JavaScript, SQLite", "https://github.com/", "https://example.com/"),
]


class Command(BaseCommand):
    help = "Populate the database with sample portfolio content."

    def add_arguments(self, parser):
        parser.add_argument("--reset", action="store_true", help="Delete existing portfolio content first.")

    @transaction.atomic
    def handle(self, *args, **options):
        if options["reset"]:
            for model in (Profile, Skill, Education, Experience, Service, Certification,
                          Achievement, Testimonial, Project):
                model.objects.all().delete()

        if not Profile.objects.exists():
            profile = Profile.objects.create(
                email="your.email@example.com",
                phone="+91 98765 43210",
                location="Your City, Your Country",
                github_url="https://github.com/",
                linkedin_url="https://www.linkedin.com/",
                instagram_url="https://www.instagram.com/",
            )
            pdf = build_sample_pdf(
                "Your Name - Resume",
                [
                    "Python Full Stack Developer",
                    "",
                    "This is a sample resume. Replace it with your own PDF",
                    "from Admin > Core > Profile > Resume.",
                    "",
                    "Skills: Python, Django, HTML5, CSS3, JavaScript, Bootstrap,",
                    "MySQL, SQLite, Git, GitHub, REST API",
                ],
            )
            profile.resume.save("resume.pdf", ContentFile(pdf), save=True)

        self._fill(Skill, [Skill(name=n, icon=i, level=l, category=c, order=idx) for idx, (n, i, l, c) in enumerate(SKILLS)])
        self._fill(Education, [Education(degree=d, institution=i, period=p, grade=g, description=ds, order=idx) for idx, (d, i, p, g, ds) in enumerate(EDUCATION)])
        self._fill(Experience, [Experience(kind=k, role=r, organization=o, period=p, description=d, order=idx) for idx, (k, r, o, p, d) in enumerate(EXPERIENCES)])
        self._fill(Service, [Service(title=t, description=d, icon=i, order=idx) for idx, (t, d, i) in enumerate(SERVICES)])
        self._fill(Certification, [Certification(name=n, organization=o, completed_on=d, order=idx) for idx, (n, o, d) in enumerate(CERTIFICATIONS)])
        self._fill(Achievement, [Achievement(title=t, description=d, achieved_on=dt, icon=i, order=idx) for idx, (t, d, dt, i) in enumerate(ACHIEVEMENTS)])
        self._fill(Testimonial, [Testimonial(name=n, designation=d, feedback=f, rating=r, order=idx) for idx, (n, d, f, r) in enumerate(TESTIMONIALS)])
        self._fill(Project, [Project(title=t, description=d, technologies=te, github_url=g, live_url=l, order=idx) for idx, (t, d, te, g, l) in enumerate(PROJECTS)])

        self.stdout.write(self.style.SUCCESS("Sample portfolio content is ready."))

    def _fill(self, model, objects):
        if not model.objects.exists():
            model.objects.bulk_create(objects)
