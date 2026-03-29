from django.contrib import admin

from .models import VoiceRecord


@admin.register(VoiceRecord)
class VoiceRecordAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "extracted_command", "extracted_identifier", "status", "created_at")
    list_filter = ("status", "extracted_command", "created_at")
    search_fields = ("id", "recognized_text", "extracted_identifier", "user__username")
    readonly_fields = ("created_at", "updated_at")
