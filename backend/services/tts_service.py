import sys
from pathlib import Path

from services.providers.gtts_provider import GTTsProvider
from services.providers.pyttsx3_provider import Pyttsx3Provider
from utils.logger import log_event

def get_app_dir():
        if getattr(sys, "frozen", False):
            return Path(sys.executable).parent
        return Path(__file__).resolve().parent.parent

class TTSService:
    def __init__(self):
        self.service_ready = True
        self.gtts_provider = GTTsProvider()
        self.pyttsx3_provider = Pyttsx3Provider()

    async def synthesize(self, text: str, language: str) -> dict:
        """Generate translated speech with provider selection and fallback orchestration."""
        try:
            if not text or len(text.strip()) == 0:
                return {"error": "Text cannot be empty"}

            normalized_language = self._normalize_language(language)
            audio_path = self._get_output_path()
            print("OUTPUT PATH:", audio_path)

            try:
                result = await self.gtts_provider.synthesize(text, normalized_language, audio_path)
            except Exception as gtts_error:
                can_use_local_voice = normalized_language.lower().startswith(("zh", "en"))

                if can_use_local_voice and self.pyttsx3_provider.is_available():
                    result = await self.pyttsx3_provider.synthesize(text, normalized_language, audio_path)
                else:
                    return {
                        "error": (
                            f"TTS synthesis failed: {str(gtts_error)}. "
                            "当前语言需要在线语音服务，但本地回退语音不支持该语言。"
                        )
                    }

            if result is None or "error" in result:
                return result if result is not None else {"error": "TTS synthesis failed"}

            result["audio_path"] = "outputs/translated.mp3"

            log_event(
                "tts",
                translated_text=text,
                tts_provider=result.get("provider", "unknown"),
                audio_path=result["audio_path"],
            )
            return result

        except Exception as e:
            log_event("error", error=f"TTS synthesis failed: {str(e)}")
            return {"error": f"TTS synthesis failed: {str(e)}"}
    
    
    
    def _get_output_path(self) -> Path:
        output_dir = get_app_dir() / "outputs"
        output_dir.mkdir(exist_ok=True)
        return output_dir / "translated.mp3"


    def _normalize_language(self, language: str) -> str:
        normalized = (language or "").strip().replace("_", "-")
        if normalized.lower().startswith("zh"):
            return "zh-CN"
        if normalized.lower().startswith("en"):
            return "en-US"
        if normalized.lower().startswith("ja"):
            return "ja-JP"
        if normalized.lower().startswith("es"):
            return "es-ES"
        if normalized.lower().startswith("fr"):
            return "fr-FR"
        if normalized.lower().startswith("de"):
            return "de-DE"
        return normalized


tts_service = TTSService()
