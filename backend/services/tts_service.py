from pathlib import Path

from services.providers.edge_provider import EdgeTTSProvider
from services.providers.pyttsx3_provider import Pyttsx3Provider
from utils.logger import log_event


class TTSService:
    def __init__(self):
        self.service_ready = True
        self.edge_provider = EdgeTTSProvider()
        self.pyttsx3_provider = Pyttsx3Provider()

    async def synthesize(self, text: str, language: str) -> dict:
        """Generate translated speech with provider selection and fallback orchestration."""
        try:
            if not text or len(text.strip()) == 0:
                return {"error": "Text cannot be empty"}

            audio_path = self._get_output_path()

            try:
                result = await self.edge_provider.synthesize(text, language, audio_path)
            except Exception as edge_error:
                if not self.pyttsx3_provider.is_available():
                    return {"error": f"TTS synthesis failed: {str(edge_error)}. pyttsx3 fallback unavailable."}
                result = await self.pyttsx3_provider.synthesize(text, language, audio_path)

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
        output_dir = Path(__file__).resolve().parent.parent / "outputs"
        output_dir.mkdir(exist_ok=True)
        return output_dir / "translated.mp3"


tts_service = TTSService()
