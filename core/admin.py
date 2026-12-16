from django.contrib import admin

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


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ("name", "role", "email")
    fieldsets = (
        ("Hero", {"fields": ("name", "role", "typing_roles", "intro", "profile_image")}),
        (
            "About Me",
            {
                "fields": (
                    "about_image",
                    "about_text",
                    "career_objective",
                    "personal_summary",
                    "technical_interests",
                    "experience_label",
                )
            },
        ),
        ("Resume", {"fields": ("resume",)}),
        ("Contact & Social", {"fields": ("email", "phone", "location", "github_url", "linkedin_url", "instagram_url")}),
    )

    def has_add_permission(self, request):
        # The site needs exactly one profile.
        return not Profile.objects.exists()


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "level", "order")
    list_editable = ("level", "order")
    list_filter = ("category",)
    search_fields = ("name",)


@admin.register(Education)
class EducationAdmin(admin.ModelAdmin):
    list_display = ("degree", "institution", "period", "grade", "order")
    list_editable = ("order",)
    search_fields = ("degree", "institution")


@admin.register(Experience)
class ExperienceAdmin(admin.ModelAdmin):
    list_display = ("role", "organization", "kind", "period", "order")
    list_editable = ("order",)
    list_filter = ("kind",)
    search_fields = ("role", "organization")


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ("title", "icon", "order")
    list_editable = ("order",)


@admin.register(Certification)
class CertificationAdmin(admin.ModelAdmin):
    list_display = ("name", "organization", "completed_on", "order")
    list_editable = ("order",)
    search_fields = ("name", "organization")


@admin.register(Achievement)
class AchievementAdmin(admin.ModelAdmin):
    list_display = ("title", "achieved_on", "order")
    list_editable = ("order",)


@admin.register(Testimonial)
class TestimonialAdmin(admin.ModelAdmin):
    list_display = ("name", "designation", "rating", "order")
    list_editable = ("order",)
    search_fields = ("name", "designation")
