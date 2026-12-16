from .models import Profile


def site_profile(request):
    """Expose `profile` to every template. Falls back to defaults if none exists yet."""
    return {"profile": Profile.objects.first() or Profile()}
