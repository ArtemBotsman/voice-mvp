from datetime import datetime, time

from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.http import HttpRequest, HttpResponse, HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from history.models import RecordCorrection
from recognition.models import VoiceRecord
from users.models import UserProfile

User = get_user_model()
ALLOWED_COMMANDS = {choice[0] for choice in VoiceRecord.CommandChoices.choices}


def _is_blocked(user) -> bool:
    profile = UserProfile.objects.filter(user=user).first()
    return bool(profile and profile.is_blocked)


@login_required
def record_list(request: HttpRequest) -> HttpResponse:
    if _is_blocked(request.user):
        return HttpResponseForbidden("Пользователь заблокирован.")

    records = VoiceRecord.objects.select_related("user").all()

    date_from = request.GET.get("date_from", "").strip()
    date_to = request.GET.get("date_to", "").strip()
    command = request.GET.get("command", "").strip()
    identifier = request.GET.get("identifier", "").strip()
    user_id = request.GET.get("user", "").strip()

    if date_from:
        try:
            dt_from = timezone.make_aware(datetime.combine(datetime.fromisoformat(date_from).date(), time.min))
            records = records.filter(created_at__gte=dt_from)
        except ValueError:
            pass
    if date_to:
        try:
            dt_to = timezone.make_aware(datetime.combine(datetime.fromisoformat(date_to).date(), time.max))
            records = records.filter(created_at__lte=dt_to)
        except ValueError:
            pass
    if command:
        records = records.filter(extracted_command=command)
    if identifier:
        records = records.filter(extracted_identifier__icontains=identifier)

    profile = UserProfile.objects.filter(user=request.user).first()
    is_admin = bool(profile and profile.role == UserProfile.Roles.ADMIN)
    if is_admin and user_id:
        records = records.filter(user_id=user_id)
    elif not is_admin:
        records = records.filter(user=request.user)

    context = {
        "records": records,
        "users": User.objects.all().order_by("username") if is_admin else [],
        "commands": VoiceRecord.CommandChoices.choices,
        "is_admin": is_admin,
    }
    return render(request, "history/list.html", context)


@login_required
def record_detail(request: HttpRequest, record_id) -> HttpResponse:
    if _is_blocked(request.user):
        return HttpResponseForbidden("Пользователь заблокирован.")

    record = get_object_or_404(VoiceRecord.objects.select_related("user"), id=record_id)
    profile = UserProfile.objects.filter(user=request.user).first()
    is_admin = bool(profile and profile.role == UserProfile.Roles.ADMIN)
    if not is_admin and record.user_id != request.user.id:
        return HttpResponseForbidden("Недостаточно прав.")

    if request.method == "POST":
        previous = {
            "recognized_text": record.recognized_text,
            "normalized_text": record.normalized_text,
            "command": record.extracted_command or "",
            "identifier": record.extracted_identifier or "",
        }

        new_recognized_text = request.POST.get("recognized_text", "").strip()
        new_normalized_text = request.POST.get("normalized_text", "").strip()
        new_command = request.POST.get("extracted_command", "").strip()
        new_identifier = request.POST.get("extracted_identifier", "").strip()
        action = request.POST.get("action")
        comment = request.POST.get("comment", "").strip()

        if new_command and new_command not in ALLOWED_COMMANDS:
            messages.error(request, "Недопустимая команда.")
            return redirect("history:detail", record_id=record.id)

        record.recognized_text = new_recognized_text
        record.normalized_text = new_normalized_text
        record.extracted_command = new_command or None
        record.extracted_identifier = new_identifier or None

        if action == "confirm":
            record.is_confirmed = True
            record.status = VoiceRecord.StatusChoices.CONFIRMED
        else:
            record.is_confirmed = False
            record.status = VoiceRecord.StatusChoices.CORRECTED

        record.save()

        RecordCorrection.objects.create(
            record=record,
            edited_by=request.user,
            previous_recognized_text=previous["recognized_text"],
            new_recognized_text=record.recognized_text,
            previous_normalized_text=previous["normalized_text"],
            new_normalized_text=record.normalized_text,
            previous_command=previous["command"],
            new_command=record.extracted_command or "",
            previous_identifier=previous["identifier"],
            new_identifier=record.extracted_identifier or "",
            comment=comment,
        )

        messages.success(request, "Запись обновлена.")
        return redirect("history:detail", record_id=record.id)

    corrections = record.corrections.select_related("edited_by").all()
    return render(
        request,
        "history/detail.html",
        {
            "record": record,
            "commands": VoiceRecord.CommandChoices.choices,
            "corrections": corrections,
        },
    )
