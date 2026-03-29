import uuid

from django.conf import settings
from django.db import models
from django.utils import timezone


def audio_upload_to(instance, filename: str) -> str:
    now = timezone.now()
    return f"audio/{now:%Y/%m/%d}/{filename}"


class VoiceRecord(models.Model):
    class CommandChoices(models.TextChoices):
        REGISTER = "Зарегистрировать", "Зарегистрировать"
        START_PROCESSING = "Начать обработку", "Начать обработку"
        CANCEL_PROCESSING = "Отменить обработку", "Отменить обработку"
        CANCEL_REGISTRATION = "Отменить регистрацию", "Отменить регистрацию"
        FINISH_PROCESSING = "Завершить обработку", "Завершить обработку"

    class StatusChoices(models.TextChoices):
        NEW = "new", "New"
        CORRECTED = "corrected", "Corrected"
        CONFIRMED = "confirmed", "Confirmed"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="voice_records")
    audio_file = models.FileField(upload_to=audio_upload_to)
    duration_seconds = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    recognized_text = models.TextField(blank=True)
    normalized_text = models.TextField(blank=True)
    extracted_command = models.CharField(max_length=50, choices=CommandChoices.choices, null=True, blank=True)
    extracted_identifier = models.CharField(max_length=64, null=True, blank=True)
    status = models.CharField(max_length=20, choices=StatusChoices.choices, default=StatusChoices.NEW)
    is_confirmed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.id} | {self.extracted_command or 'unknown'}"
