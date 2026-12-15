from django.contrib import admin

from .models import ScoreSubmission


@admin.register(ScoreSubmission)
class ScoreSubmissionAdmin(admin.ModelAdmin):
    list_display = ("created_at", "risk_index", "level", "partner", "questionnaire_version")
    list_filter = ("level", "partner", "created_at")

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False
