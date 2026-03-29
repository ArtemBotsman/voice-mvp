from django.contrib import admin

from .models import RecordCorrection


@admin.register(RecordCorrection)
class RecordCorrectionAdmin(admin.ModelAdmin):
    list_display = ("record", "edited_by", "new_command", "new_identifier", "created_at")
    list_filter = ("new_command", "created_at")
    search_fields = ("record__id", "edited_by__username", "new_identifier", "comment")
    readonly_fields = ("created_at",)
