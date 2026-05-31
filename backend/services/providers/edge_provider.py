from pathlib import Path

import edge_tts

from services.providers.base_provider import TTSProvider


class EdgeTTSProvider(TTSProvider):
    provider_name = "edge-tts"

    def _voice_for_language(self, language: str) -> str:
        voice_map = {
            "zh": "zh-CN-XiaoxiaoNeural",
            "zh-CN": "zh-CN-XiaoxiaoNeural",
            "zh-TW": "zh-TW-HsiaoYuNeural",
            "en": "en-US-AriaNeural",
            "en-US": "en-US-AriaNeural",
            "en-GB": "en-GB-SoniaNeural",
        }
        return voice_map.get(language, "en-US-AriaNeural")

    async def synthesize(self, text: str, language: str, audio_path: Path) -> dict:
        voice = self._voice_for_language(language)
        communicate = edge_tts.Communicate(text, voice)
        with open(audio_path, "wb") as file_handle:
            async for chunk in communicate.stream():
                if chunk["type"] == "audio":
                    file_handle.write(chunk["data"])

        return {
            "audio_path": str(audio_path),
            "language": language,
            "provider": self.provider_name,
            "cached": False,
        }