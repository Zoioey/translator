from abc import ABC, abstractmethod
from pathlib import Path


class TTSProvider(ABC):
    provider_name = "unknown"

    @abstractmethod
    async def synthesize(self, text: str, language: str, audio_path: Path) -> dict:
        raise NotImplementedError

    def is_available(self) -> bool:
        return True