from django.db import models

from core.models import OrderedModel, split_csv


class Project(OrderedModel):
    title = models.CharField(max_length=150)
    description = models.TextField()
    image = models.ImageField(upload_to="projects/", blank=True)
    technologies = models.CharField(max_length=300, help_text="Comma-separated, e.g. Python, Django, Bootstrap")
    github_url = models.URLField(blank=True)
    live_url = models.URLField("live demo URL", blank=True)
    is_published = models.BooleanField(default=True, help_text="Untick to hide from the website.")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta(OrderedModel.Meta):
        pass

    def __str__(self):
        return self.title

    @property
    def tech_list(self):
        return split_csv(self.technologies)
