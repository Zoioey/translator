from fastapi import APIRouter, File, UploadFile, Query
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
import os
from pathlib import Path
from services.asr_service import asr_service
from services.translation_service import translation_service
from services.tts_service import tts_service

router = APIRouter()

# Pydantic models for validation
class ASRRequest(BaseModel):
    filepath: str = Field(..., min_length=1, description="Path to the audio file to transcribe (e.g., 'uploads/audio.mp3')")

class TranslateRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=5000, description="Text to translate")
    source_language: str = Field(..., min_length=2, max_length=5, description="Source language code (e.g., 'en', 'zh', 'auto')")
    target_language: str = Field(..., min_length=2, max_length=5, description="Target language code (e.g., 'zh', 'en')")

class TranslateResponse(BaseModel):
    original_text: str
    translated_text: str
    source_language: str
    target_language: str

class TTSRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=5000, description="Text to synthesize")
    language: str = Field(..., min_length=2, max_length=5, description="Language code (e.g., 'en', 'zh', 'zh-CN')")

class TTSResponse(BaseModel):
    audio_path: str
    language: str
    provider: str = Field(default="unknown", description="TTS provider used (edge-tts, pyttsx3, or cache)")
    cached: bool = Field(default=False, description="Whether the audio was retrieved from cache")

@router.get("/test")
async def test_endpoint():
    return {"message": "API router is working correctly"}

@router.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    """
    Upload an audio file to the server
    Supported formats: mp3, wav, m4a
    """
    # Validate file extension
    allowed_extensions = {".mp3", ".wav", ".m4a"}
    file_extension = Path(file.filename).suffix.lower()

    if file_extension not in allowed_extensions:
        return JSONResponse(
            status_code=400,
            content={
                "error": f"File type not supported. Allowed types: {', '.join(allowed_extensions)}"
            }
        )

    # Create uploads directory if it doesn't exist
    uploads_dir = Path("uploads")
    uploads_dir.mkdir(exist_ok=True)

    # Save file with original filename
    file_path = uploads_dir / file.filename
    with open(file_path, "wb") as buffer:
        buffer.write(await file.read())

    # Get file size
    file_size = os.path.getsize(file_path)

    return {
        "filename": file.filename,
        "filepath": str(file_path),
        "size": file_size
    }


@router.post("/asr")
async def asr_transcription(request: ASRRequest):
    print("ASR ROUTE VERSION 2026-05-31")
    """
    Transcribe audio file to text using faster-whisper with auto language detection
    """
    try:
        # Validate that the file exists
        if not os.path.exists(request.filepath):
            return JSONResponse(
                status_code=404,
                content={"error": f"File not found: {request.filepath}"}
            )

        # Additional check to ensure the file is in the uploads directory for security
        uploads_dir = Path("uploads").resolve()
        requested_path = Path(request.filepath).resolve()

        if not str(requested_path).startswith(str(uploads_dir)):
            return JSONResponse(
                status_code=400,
                content={"error": "Invalid file path. File must be in uploads directory."}
            )

        # Perform transcription
        result = asr_service.transcribe(request.filepath)

        if result is None or "error" in result:
            return JSONResponse(
                status_code=500,
                content={"error": result.get("error", "Transcription failed")}
            )

        return {
            "transcription": result.get("transcription", ""),
            "detected_language": result.get("detected_language"),
            "language_probability": result.get("language_probability"),
            "duration": result.get("duration"),
            "filepath": request.filepath
        }
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"error": f"ASR processing error: {str(e)}"}
        )

@router.post("/translate")
async def translate_text(request: TranslateRequest):
    """
    Translate text from source language to target language
    Uses deep-translator with free Google Translate backend
    """
    try:
        # Validate request
        if not request.text or len(request.text.strip()) == 0:
            return JSONResponse(
                status_code=400,
                content={"error": "Text cannot be empty"}
            )

        if len(request.text) > 5000:
            return JSONResponse(
                status_code=400,
                content={"error": "Text exceeds maximum length of 5000 characters"}
            )

        # Perform translation
        result = translation_service.translate(
            text=request.text,
            source_lang=request.source_language,
            target_lang=request.target_language
        )

        # Check for errors in translation result
        if result is None or "error" in result:
            error_msg = result.get("error", "Translation failed") if result else "Translation returned None"
            return JSONResponse(
                status_code=500,
                content={"error": error_msg}
            )

        return {
            "original_text": result.get("original_text"),
            "translated_text": result.get("translated_text"),
            "source_language": result.get("source_language"),
            "target_language": result.get("target_language")
        }

    except ValueError as e:
        return JSONResponse(
            status_code=400,
            content={"error": f"Validation error: {str(e)}"}
        )
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"error": f"Translation processing error: {str(e)}"}
        )

@router.post("/tts")
async def text_to_speech(request: TTSRequest) -> TTSResponse:
    """
    Generate speech from text using edge-tts (Microsoft TTS)
    Supports 100+ languages with free, high-quality voices
    """
    try:
        # Validate request
        if not request.text or len(request.text.strip()) == 0:
            return JSONResponse(
                status_code=400,
                content={"error": "Text cannot be empty"}
            )

        if len(request.text) > 5000:
            return JSONResponse(
                status_code=400,
                content={"error": "Text exceeds maximum length of 5000 characters"}
            )

        # Perform TTS synthesis
        result = await tts_service.synthesize(
            text=request.text,
            language=request.language
        )

        # Check for errors
        if result is None or "error" in result:
            error_msg = result.get("error", "TTS synthesis failed") if result else "TTS returned None"
            return JSONResponse(
                status_code=500,
                content={"error": error_msg}
            )

        return TTSResponse(
            audio_path=result.get("audio_path"),
            language=result.get("language"),
            provider=result.get("provider", "unknown"),
            cached=result.get("cached", False)
        )

    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"error": f"TTS processing error: {str(e)}"}
        )