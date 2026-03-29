import uuid

from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion
import recognition.models


class Migration(migrations.Migration):
    initial = True

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="VoiceRecord",
            fields=[
                ("id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("audio_file", models.FileField(upload_to=recognition.models.audio_upload_to)),
                ("duration_seconds", models.DecimalField(blank=True, decimal_places=2, max_digits=8, null=True)),
                ("recognized_text", models.TextField(blank=True)),
                ("normalized_text", models.TextField(blank=True)),
                (
                    "extracted_command",
                    models.CharField(
                        blank=True,
                        choices=[
                            ("Зарегистрировать", "Зарегистрировать"),
                            ("Начать обработку", "Начать обработку"),
                            ("Отменить обработку", "Отменить обработку"),
                            ("Отменить регистрацию", "Отменить регистрацию"),
                            ("Завершить обработку", "Завершить обработку"),
                        ],
                        max_length=50,
                        null=True,
                    ),
                ),
                ("extracted_identifier", models.CharField(blank=True, max_length=64, null=True)),
                ("status", models.CharField(choices=[("new", "New"), ("corrected", "Corrected"), ("confirmed", "Confirmed")], default="new", max_length=20)),
                ("is_confirmed", models.BooleanField(default=False)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                (
                    "user",
                    models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="voice_records", to=settings.AUTH_USER_MODEL),
                ),
            ],
            options={"ordering": ["-created_at"]},
        ),
    ]
