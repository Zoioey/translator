from pathlib import Path

import asyncio
import pyttsx3

from services.providers.base_provider import TTSProvider


class Pyttsx3Provider(TTSProvider):
    provider_name = "pyttsx3"

    def __init__(self):
        self._engine = None
        self._available = False

        try:
            self._engine = pyttsx3.init()
            self._engine.setProperty("rate", 150)
            self._available = True
        except Exception as exc:
            print(f"Warning: pyttsx3 initialization failed: {exc}")
            self._engine = None
            self._available = False

    def is_available(self) -> bool:
        return self._available and self._engine is not None

    async def synthesize(self, text: str, language: str, audio_path: Path) -> dict:
        if not self.is_available():
            return {"error": "pyttsx3 provider unavailable"}

        try:
            await asyncio.to_thread(self._synthesize_sync, text, audio_path)
            return {
                "audio_path": str(audio_path),
                "language": language,
                "provider": self.provider_name,
                "cached": False,
            }
        except Exception as exc:
            return {"error": f"pyttsx3 synthesis failed: {str(exc)}"}

    def _synthesize_sync(self, text: str, audio_path: Path) -> None:
        self._engine.save_to_file(text, str(audio_path))
        self._engine.runAndWait()