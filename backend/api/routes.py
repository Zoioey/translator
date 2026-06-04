from fastapi import APIRouter, File, UploadFile, Query, Request
from fastapi.responses import JSONResponse, FileResponse
from pydantic import BaseModel, Field
import os
from pathlib import Path
from services.asr_service import asr_service
from services.translation_service import translation_service
from services.tts_service import tts_service, get_app_dir
from utils.logger import log_event, log_error
from utils.logger import get_log_path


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
        log_error(
            f"File type not supported. Allowed types: {', '.join(allowed_extensions)}",
            filename=file.filename,
        )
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

    log_event(
        "upload",
        filename=file.filename,
        audio_path=str(file_path),
    )

    # Get file size
    file_size = os.path.getsize(file_path)

    return {
        "filename": file.filename,
        "filepath": str(file_path),
        "size": file_size
    }


@router.post("/asr")
async def asr_transcription(request: ASRRequest):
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
            log_error(result.get("error", "Transcription failed"), filename=Path(request.filepath).name)
            return JSONResponse(
                status_code=500,
                content={"error": result.get("error", "Transcription failed")}
            )

        log_event(
            "asr",
            filename=Path(request.filepath).name,
            asr_text=result.get("transcription", ""),
            detected_language=result.get("detected_language", ""),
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
            log_error(error_msg)
            return JSONResponse(
                status_code=500,
                content={"error": error_msg}
            )

        log_event(
            "translate",
            asr_text=result.get("original_text", ""),
            translated_text=result.get("translated_text", ""),
            source_language=result.get("source_language"),
            target_language=result.get("target_language"),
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
            log_error(error_msg)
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


@router.get("/download-url")
async def get_download_url(request: Request):
    """Return an absolute URL that the frontend can use to download the run.log file."""
    base = str(request.base_url).rstrip("/")
    download_path = f"{base}/api/v1/download/runlog"
    return JSONResponse({"download_url": download_path})


@router.get("/download/runlog")
async def download_runlog():
    """Serve the run.log file with Content-Disposition attachment so browsers download it."""
    try:
        path = get_log_path()
        if not path.exists():
            return JSONResponse(status_code=404, content={"error": "run.txt not found"})

        return FileResponse(path, media_type="text/plain", filename="run.txt")
    except Exception as e:
        return JSONResponse(status_code=500, content={"error": f"Could not read log: {str(e)}"})
    

@router.get("/audio")
async def get_audio():
    audio_file = Path("outputs") / "translated.mp3"
    audio_file = get_app_dir() / "outputs" / "translated.mp3"

    if not audio_file.exists():
        return JSONResponse(
            status_code=404,
            content={"error": "Audio file not found"}
        )

    return FileResponse(
        path=audio_file,
        media_type="audio/mpeg",
        filename="translated.mp3"
    )