"""
Speech input/output wrappers with graceful degradation.

- STT: OpenAI Whisper (optional dependency: `pip install openai-whisper`,
  which also needs ffmpeg on the system and downloads model weights).
- TTS: pyttsx3 (optional) or the `espeak` / `espeak-ng` system binary.

Nothing here is required for the offline text demo. Every function reports
clearly when its optional dependency is missing instead of failing obscurely
or pretending to have produced audio.
"""

from __future__ import annotations

import shutil
import subprocess


class DependencyMissing(RuntimeError):
    pass


def whisper_available() -> bool:
    try:
        import whisper  # noqa: F401
    except ImportError:
        return False
    return True


def transcribe_audio(audio_path: str, model_name: str = "base",
                     language: str | None = None) -> str:
    """
    Transcribe an audio file with Whisper.

    language: "ur" for Urdu, "en" for English, or None to let Whisper detect.
    Raises DependencyMissing with install instructions if Whisper is absent.
    """
    try:
        import whisper
    except ImportError as exc:
        raise DependencyMissing(
            "Whisper is not installed. Optional install: "
            "pip install openai-whisper  (also install ffmpeg). "
            "The text-mode demo in main.py works without it."
        ) from exc
    model = whisper.load_model(model_name)
    result = model.transcribe(audio_path, language=language)
    return str(result.get("text", "")).strip()


def tts_backend() -> str | None:
    """Return the first available TTS backend name, or None."""
    try:
        import pyttsx3  # noqa: F401
        return "pyttsx3"
    except ImportError:
        pass
    for binary in ("espeak-ng", "espeak"):
        if shutil.which(binary):
            return binary
    return None


def speak(text: str, language: str = "en") -> str:
    """
    Speak text aloud using an optional TTS backend.

    Returns the backend used. Raises DependencyMissing if none is available.
    Note: espeak's Urdu voice (if installed) is robotic; pyttsx3 quality
    depends on the operating system's voices. Neither is claimed to sound
    like a native speaker.
    """
    backend = tts_backend()
    if backend is None:
        raise DependencyMissing(
            "No TTS backend found. Optional installs: pip install pyttsx3, "
            "or install espeak-ng from your OS package manager."
        )
    if backend == "pyttsx3":
        import pyttsx3

        engine = pyttsx3.init()
        engine.say(text)
        engine.runAndWait()
        return backend
    voice = "ur" if language == "ur" else "en"
    subprocess.run([backend, "-v", voice, text], check=False)
    return backend


def speech_status() -> dict[str, object]:
    """Report which optional speech components are present on this machine."""
    return {
        "whisper_stt": whisper_available(),
        "ffmpeg": bool(shutil.which("ffmpeg")),
        "tts_backend": tts_backend(),
    }
