import os
from pathlib import Path
from typing import Optional, Dict, Any
from faster_whisper import WhisperModel

class ASRService:
    def __init__(self):
        print("Initializing ASR Service with faster-whisper (tiny model)...")
        try:
            self.model = WhisperModel("tiny", device="cpu", compute_type="int8")
            print("Faster-whisper model loaded successfully")
            self.model_loaded = True
        except Exception as e:
            print(f"Error loading faster-whisper model: {str(e)}")
            self.model_loaded = False
            self.model = None

    def transcribe(self, audio_path: str) -> Optional[Dict[str, Any]]:
        """
        Transcribe audio file to text using faster-whisper with language detection

        Args:
            audio_path: Path to the audio file

        Returns:
            Dict with transcription, detected_language, and language_probability
        """
        try:
            if not os.path.exists(audio_path):
                raise FileNotFoundError(f"Audio file not found: {audio_path}")

            if not self.model_loaded or self.model is None:
                raise RuntimeError("Whisper model not loaded. Check if dependencies are installed.")

            print(f"Transcribing: {audio_path}")

            segments, info = self.model.transcribe(audio_path)
            transcription = "".join(segment.text for segment in segments).strip()

            result = {
                "transcription": transcription,
                "detected_language": info.language,
                "language_probability": info.language_probability,
                "duration": info.duration
            }

            print(f"Transcription complete: {transcription[:50]}... (Language: {info.language})")
            return result

        except FileNotFoundError as e:
            print(f"File error: {str(e)}")
            return {
                "error": str(e),
                "transcription": None,
                "detected_language": None
            }
        except Exception as e:
            print(f"Transcription error: {str(e)}")
            return {
                "error": str(e),
                "transcription": None,
                "detected_language": None
            }

asr_service = ASRService()
