from pathlib import Path
import asyncio

from gtts import gTTS
from pykakasi import kakasi

from services.providers.base_provider import TTSProvider


class GTTsProvider(TTSProvider):
    provider_name = "gtts"

    def __init__(self):
        self._kakasi = None
        try:
            converter = kakasi()
            converter.setMode("J", "a")
            converter.setMode("K", "a")
            converter.setMode("H", "a")
            converter.setMode("r", "Hepburn")
            converter.setMode("s", True)
            self._kakasi = converter.getConverter()
        except Exception:
            self._kakasi = None

    def _language_code_for_tts(self, language: str) -> str:
        normalized = (language or "").strip().replace("_", "-")
        if normalized.lower().startswith("zh"):
            return "zh-CN"
        if normalized.lower().startswith("ja"):
            return "ja"
        if normalized.lower().startswith("es"):
            return "es"
        if normalized.lower().startswith("fr"):
            return "fr"
        if normalized.lower().startswith("de"):
            return "de"
        if normalized.lower().startswith("ko"):
            return "ko"
        return "en"

    def _romanize_japanese(self, text: str) -> str:
        if not self._kakasi:
            return text

        try:
            romanized = self._kakasi.do(text)
            return romanized.replace("\n", " ").strip()
        except Exception:
            return text

    async def synthesize(self, text: str, language: str, audio_path: Path) -> dict:
        language_code = self._language_code_for_tts(language)
        text_to_speak = text

        if language_code == "ja":
            text_to_speak = self._romanize_japanese(text)

        def _save() -> None:
            gtts = gTTS(text=text_to_speak, lang=language_code, slow=False)
            gtts.save(str(audio_path))

        await asyncio.to_thread(_save)

        return {
            "audio_path": str(audio_path),
            "language": language,
            "provider": self.provider_name,
            "cached": False,
        }