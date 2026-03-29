import json
import os
import wave
from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv
from vosk import KaldiRecognizer, Model

from recognition.services.parser import COMMANDS, parse_recognition_result

load_dotenv()

DOMAIN_GRAMMAR = [
    *[command.lower() for command in COMMANDS],
    "номер",
    "плавки",
    "трубы",
    "труба",
    "код",
    "идентификатор",
    "[unk]",
]


@lru_cache(maxsize=1)
def get_vosk_model(model_path: str | None = None) -> Model:
    resolved_path = model_path or os.getenv("VOSK_MODEL_PATH", "models/vosk-model-ru")
    return Model(resolved_path)


def _collect_transcript(path: Path, model: Model, grammar: list[str] | None = None) -> str:
    with wave.open(str(path), "rb") as wf:
        if grammar:
            recognizer = KaldiRecognizer(model, wf.getframerate(), json.dumps(grammar, ensure_ascii=False))
        else:
            recognizer = KaldiRecognizer(model, wf.getframerate())
        recognizer.SetWords(True)
        chunks: list[str] = []

        while True:
            data = wf.readframes(4000)
            if not data:
                break
            if recognizer.AcceptWaveform(data):
                part = json.loads(recognizer.Result()).get("text", "").strip()
                if part:
                    chunks.append(part)

        final_part = json.loads(recognizer.FinalResult()).get("text", "").strip()
        if final_part:
            chunks.append(final_part)

    return " ".join(chunks).strip()


def _result_score(parsed: dict) -> int:
    score = 0
    if parsed.get("extracted_command"):
        score += 2
    if parsed.get("extracted_identifier"):
        score += 1
    return score


def transcribe_wav_file(wav_path: str | Path, model_path: str | None = None) -> str:
    """
    Transcribe WAV mono 16k file using local VOSK model.
    Uses domain-biased grammar as fallback for command-heavy phrases.
    """
    path = Path(wav_path)
    model = get_vosk_model(model_path)

    generic_text = _collect_transcript(path, model, grammar=None)
    generic_parsed = parse_recognition_result(generic_text)
    if generic_parsed.get("extracted_command"):
        return generic_text

    biased_text = _collect_transcript(path, model, grammar=DOMAIN_GRAMMAR)
    biased_parsed = parse_recognition_result(biased_text)
    return biased_text if _result_score(biased_parsed) > _result_score(generic_parsed) else generic_text
