from django.http import FileResponse, Http404
from django.shortcuts import render
from django.utils.text import slugify

from contact.forms import ContactForm
from projects.models import Project

from .models import (
    Achievement,
    Certification,
    Education,
    Experience,
    Profile,
    Service,
    Skill,
    Testimonial,
)


def get_home_context(contact_form=None):
    """All data for the single-page portfolio (shared with the contact view)."""
    return {
        "skills": Skill.objects.all(),
        "educations": Education.objects.all(),
        "experiences": Experience.objects.all(),
        "projects": Project.objects.filter(is_published=True),
        "services": Service.objects.all(),
        "certifications": Certification.objects.all(),
        "achievements": Achievement.objects.all(),
        "testimonials": Testimonial.objects.all(),
        "contact_form": contact_form or ContactForm(),
    }


def home(request):
    return render(request, "home.html", get_home_context())


def download_resume(request):
    """Send the uploaded resume as a file download."""
    profile = Profile.objects.first()
    if not profile or not profile.resume:
        raise Http404("No resume has been uploaded yet.")
    try:
        handle = profile.resume.open("rb")
    except FileNotFoundError:
        raise Http404("Resume file is missing on the server.")
    filename = f"{slugify(profile.name) or 'resume'}-resume.pdf"
    return FileResponse(handle, as_attachment=True, filename=filename)
