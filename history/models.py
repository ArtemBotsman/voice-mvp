import uuid

from django.conf import settings
from django.db import models

from recognition.models import VoiceRecord


class RecordCorrection(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    record = models.ForeignKey(VoiceRecord, on_delete=models.CASCADE, related_name="corrections")
    edited_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="record_corrections")
    previous_recognized_text = models.TextField(blank=True)
    new_recognized_text = models.TextField(blank=True)
    previous_normalized_text = models.TextField(blank=True)
    new_normalized_text = models.TextField(blank=True)
    previous_command = models.CharField(max_length=50, blank=True)
    new_command = models.CharField(max_length=50, blank=True)
    previous_identifier = models.CharField(max_length=64, blank=True)
    new_identifier = models.CharField(max_length=64, blank=True)
    comment = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.record_id} corrected by {self.edited_by}"
