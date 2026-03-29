from pathlib import Path

from pydub import AudioSegment


def ensure_wav_mono_16k(audio_path: str | Path) -> Path:
    """
    Convert any supported audio file to WAV mono 16kHz.
    Returns path to converted WAV file.
    """
    source_path = Path(audio_path)
    target_path = source_path.with_name(f"{source_path.stem}_16k.wav")

    audio = AudioSegment.from_file(source_path)
    audio = audio.set_channels(1).set_frame_rate(16000).set_sample_width(2)
    audio.export(target_path, format="wav")
    return target_path


def get_audio_duration_seconds(audio_path: str | Path) -> float:
    """
    Return duration in seconds for uploaded audio.
    """
    source_path = Path(audio_path)
    audio = AudioSegment.from_file(source_path)
    return round(len(audio) / 1000.0, 2)
