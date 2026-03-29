import uuid

from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    initial = True

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ("recognition", "0001_initial"),
    ]

    operations = [
        migrations.CreateModel(
            name="RecordCorrection",
            fields=[
                ("id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("previous_recognized_text", models.TextField(blank=True)),
                ("new_recognized_text", models.TextField(blank=True)),
                ("previous_normalized_text", models.TextField(blank=True)),
                ("new_normalized_text", models.TextField(blank=True)),
                ("previous_command", models.CharField(blank=True, max_length=50)),
                ("new_command", models.CharField(blank=True, max_length=50)),
                ("previous_identifier", models.CharField(blank=True, max_length=64)),
                ("new_identifier", models.CharField(blank=True, max_length=64)),
                ("comment", models.CharField(blank=True, max_length=255)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                (
                    "edited_by",
                    models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="record_corrections", to=settings.AUTH_USER_MODEL),
                ),
                (
                    "record",
                    models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="corrections", to="recognition.voicerecord"),
                ),
            ],
            options={"ordering": ["-created_at"]},
        ),
    ]
