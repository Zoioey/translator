import edge_tts
import asyncio
from pathlib import Path
import os
import hashlib
import pyttsx3


class TTSService:
    def __init__(self):
        self.cache_dir = Path("tts_cache")
        self.cache_dir.mkdir(exist_ok=True)
        self.service_ready = True

        # Initialize pyttsx3 engine for fallback
        try:
            self.pyttsx3_engine = pyttsx3.init()
            self.pyttsx3_engine.setProperty('rate', 150)
            self.pyttsx3_available = True
        except Exception as e:
            print(f"Warning: pyttsx3 initialization failed: {e}")
            self.pyttsx3_engine = None
            self.pyttsx3_available = False

    async def synthesize(self, text: str, language: str) -> dict:
        """Generate speech from text using edge-tts with pyttsx3 fallback"""
        try:
            if not text or len(text.strip()) == 0:
                return {"error": "Text cannot be empty"}

            # Language to voice mapping for edge-tts
            edge_tts_voice_map = {
                "zh": "zh-CN-XiaoxiaoNeural",
                "zh-CN": "zh-CN-XiaoxiaoNeural",
                "zh-TW": "zh-TW-HsiaoYuNeural",
                "en": "en-US-AriaNeural",
                "en-US": "en-US-AriaNeural",
                "en-GB": "en-GB-SoniaNeural",
            }

            # Generate filename based on hash
            text_hash = hashlib.md5((text + language).encode()).hexdigest()
            audio_filename = f"tts_{text_hash}.mp3"
            audio_path = self.cache_dir / audio_filename

            # Return existing file if cached
            if audio_path.exists():
                return {
                    "audio_path": str(audio_path),
                    "language": language,
                    "provider": "cache",
                    "cached": True
                }

            # Try edge-tts first (primary provider)
            voice = edge_tts_voice_map.get(language, "en-US-AriaNeural")
            try:
                return await self._synthesize_with_edge_tts(text, voice, audio_path, language)
            except Exception as e:
                print(f"edge-tts failed: {e}. Falling back to pyttsx3...")

                # Fallback to pyttsx3
                if self.pyttsx3_available and self.pyttsx3_engine:
                    return self._synthesize_with_pyttsx3(text, audio_path, language)
                else:
                    return {"error": f"TTS synthesis failed: {str(e)}. pyttsx3 fallback unavailable."}

        except Exception as e:
            return {"error": f"TTS synthesis failed: {str(e)}"}

    async def _synthesize_with_edge_tts(self, text: str, voice: str, audio_path: Path, language: str) -> dict:
        """Synthesize using edge-tts (Microsoft cloud)"""
        communicate = edge_tts.Communicate(text, voice)
        with open(audio_path, "wb") as f:
            async for chunk in communicate.stream():
                if chunk["type"] == "audio":
                    f.write(chunk["data"])

        return {
            "audio_path": str(audio_path),
            "language": language,
            "provider": "edge-tts",
            "cached": False
        }

    def _synthesize_with_pyttsx3(self, text: str, audio_path: Path, language: str) -> dict:
        """Synthesize using pyttsx3 (local offline)"""
        try:
            # Set language for pyttsx3 (basic support)
            # pyttsx3 has limited language support, default to English
            self.pyttsx3_engine.save_to_file(text, str(audio_path))
            self.pyttsx3_engine.runAndWait()

            return {
                "audio_path": str(audio_path),
                "language": language,
                "provider": "pyttsx3",
                "cached": False
            }
        except Exception as e:
            return {"error": f"pyttsx3 synthesis failed: {str(e)}"}


tts_service = TTSService()
