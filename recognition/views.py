from pathlib import Path

from django.contrib.auth.decorators import login_required
from django.http import HttpRequest, HttpResponse, HttpResponseForbidden, JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_POST

from recognition.models import VoiceRecord
from recognition.services.audio_processing import ensure_wav_mono_16k, get_audio_duration_seconds
from recognition.services.parser import parse_recognition_result
from recognition.services.vosk_service import transcribe_wav_file
from users.models import UserProfile


def _is_blocked(user) -> bool:
    profile = UserProfile.objects.filter(user=user).first()
    return bool(profile and profile.is_blocked)


@login_required
@ensure_csrf_cookie
def main_page(request: HttpRequest) -> HttpResponse:
    if _is_blocked(request.user):
        return HttpResponseForbidden("Пользователь заблокирован.")
    return render(request, "recognition/main.html")


@login_required
@require_POST
def upload_audio(request: HttpRequest) -> JsonResponse:
    if _is_blocked(request.user):
        return JsonResponse({"error": "Пользователь заблокирован."}, status=403)

    uploaded = request.FILES.get("audio")
    if not uploaded:
        return JsonResponse({"error": "Файл не передан."}, status=400)

    record = VoiceRecord.objects.create(user=request.user, audio_file=uploaded)
    source_path = Path(record.audio_file.path)
    converted_path: Path | None = None

    try:
        record.duration_seconds = get_audio_duration_seconds(source_path)
        converted_path = ensure_wav_mono_16k(source_path)
        recognized_text = transcribe_wav_file(converted_path)
        parsed = parse_recognition_result(recognized_text)

        record.recognized_text = parsed["recognized_text"]
        record.normalized_text = parsed["normalized_text"]
        record.extracted_command = parsed["extracted_command"]
        record.extracted_identifier = parsed["extracted_identifier"]
        record.status = VoiceRecord.StatusChoices.NEW
        record.save()
    except Exception as exc:
        if record.audio_file:
            record.audio_file.delete(save=False)
        record.delete()
        return JsonResponse({"error": f"Ошибка обработки аудио: {exc}"}, status=400)
    finally:
        if converted_path and converted_path.exists():
            converted_path.unlink(missing_ok=True)

    return JsonResponse(
        {
            "record_id": str(record.id),
            "recognized_text": record.recognized_text,
            "normalized_text": record.normalized_text,
            "extracted_command": record.extracted_command,
            "extracted_identifier": record.extracted_identifier,
            "duration_seconds": float(record.duration_seconds or 0),
            "status": record.status,
        }
    )
