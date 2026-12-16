import logging

from django.conf import settings
from django.contrib import messages
from django.core.mail import send_mail
from django.shortcuts import redirect, render
from django.urls import reverse

from core.views import get_home_context

from .forms import ContactForm

logger = logging.getLogger(__name__)


def submit(request):
    """Handle the contact form (POST only). GET just goes back to the contact section."""
    contact_anchor = f"{reverse('core:home')}#contact"
    if request.method != "POST":
        return redirect(contact_anchor)

    form = ContactForm(request.POST)
    if form.is_valid():
        contact_message = form.save()
        _notify_owner(contact_message)
        messages.success(request, "Thank you! Your message has been sent. I will get back to you soon.")
        return redirect(contact_anchor)

    messages.error(request, "Please fix the highlighted errors and try again.")
    context = get_home_context(contact_form=form)
    context["scroll_to_contact"] = True
    return render(request, "home.html", context)


def _notify_owner(contact_message):
    """Optional email notification. A mail failure must never lose the saved message."""
    if not settings.CONTACT_NOTIFY_EMAIL:
        return
    try:
        send_mail(
            subject=f"[Portfolio] {contact_message.subject}",
            message=(
                f"From: {contact_message.name} <{contact_message.email}>\n\n{contact_message.message}"
            ),
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[settings.CONTACT_NOTIFY_EMAIL],
        )
    except Exception:  # noqa: BLE001
        logger.exception("Could not send contact notification email")
