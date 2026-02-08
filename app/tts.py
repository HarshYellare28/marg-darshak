from __future__ import annotations

from sarvamai import SarvamAI

from .config import SARVAM_API_KEY, TTS_LANGUAGE, TTS_MODEL, TTS_SPEAKER, TTS_MAX_CHARS


def synthesize(text: str) -> dict:
    if not SARVAM_API_KEY:
        raise RuntimeError("Missing SARVAM_API_KEY environment variable.")

    client = SarvamAI(api_subscription_key=SARVAM_API_KEY)
    if len(text) > TTS_MAX_CHARS:
        text = text[:TTS_MAX_CHARS]

    response = client.text_to_speech.convert(
        text=text,
        target_language_code=TTS_LANGUAGE,
        model=TTS_MODEL,
        speaker=TTS_SPEAKER,
    )
    audio_base64 = response.audios[0] if response.audios else ""
    return {
        "audio_base64": audio_base64,
        "format": "wav",
        "model": TTS_MODEL,
        "speaker": TTS_SPEAKER,
        "language": TTS_LANGUAGE,
    }
