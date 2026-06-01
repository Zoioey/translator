# Stage 5: Text-to-Speech (TTS) Module - Design Document

**Date:** 2026-05-30  
**Status:** Stage 5.1 Refactor In Progress  
**Ready for Implementation:** Yes

**Stage 5.1 Note:** Provider-specific synthesis is being split out of the orchestration layer. Cache hits must preserve the original generating provider via metadata, and `cached=true` signals retrieval from cache.

---

## Executive Summary

This document outlines the design for Speech Translator's Text-to-Speech (TTS) Module (Stage 5). The module will convert translated text to natural speech audio using **edge-tts** (free Microsoft TTS service).

**Key Decision:** Use edge-tts for best audio quality, Chinese support, and MVP compatibility while maintaining zero-cost infrastructure.

**Key Decisions:**

- ✅ Use edge-tts (free, high-quality, best Chinese support)
- ✅ Async API endpoint with caching
- ✅ MP3 format for universal browser support
- ✅ Dual audio output (original + translated)
- ✅ Synchronous processing (matches ASR/Translation pattern)

---

## 1. TTS Solution Evaluation

### 1.1 Comparative Analysis

Three free TTS solutions evaluated for MVP compatibility:

| Dimension                 | edge-tts   | pyttsx3    | Coqui TTS |
| ------------------------- | ---------- | ---------- | --------- |
| **Cost**                  | Free ✅    | Free       | Free      |
| **Audio Quality**         | ⭐⭐⭐⭐⭐ | ⭐⭐⭐     | ⭐⭐⭐⭐  |
| **Latency**               | 100-500ms  | 1-2s       | 5-10s     |
| **Chinese Support**       | ⭐⭐⭐⭐⭐ | ⭐⭐       | ⭐⭐⭐    |
| **Offline Capability**    | ❌         | ✅         | ✅        |
| **Windows Friendly**      | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐      |
| **Tauri Compatible**      | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐        |
| **Deployment Complexity** | Minimal    | Low        | High      |
| **File Size Impact**      | None       | None       | +500MB    |
| **MVP Score**             | **48/50**  | **35/50**  | **25/50** |

### 1.2 Solution Selection Rationale

**✅ SELECTED: edge-tts**

**Why edge-tts:**

1. **Audio Quality** - Microsoft professional speech engines produce natural, fluent speech
2. **Chinese Excellence** - Best support for Mandarin with multiple voice options
3. **Performance** - Fastest response time (100-500ms)
4. **Zero Deployment Overhead** - No models to download, no configuration needed
5. **Tauri-Ready** - No large files to bundle (improves desktop app packaging)
6. **Architecture Consistency** - Matches ASR/Translation pattern (third-party library wrapper)
7. **Reliability** - Microsoft-backed service with SLA
8. **MVP Perfect** - Designed for demo/presentation scenarios

**Trade-off:** Requires network connection

- ✅ Acceptable for Speech Translator (users already online for translation)
- ✅ Aligns with MVP scope (not designed for offline use)
- ✅ Consistent with translation module using Google

---

## 2. Architecture Overview

### 2.1 Data Flow

```
Frontend (Upload Page)
    ↓
User uploads audio
    ↓
POST /api/v1/upload → filepath
    ↓
POST /api/v1/asr?filepath=...
    ↓ [Returns: text + detected_language]
POST /api/v1/translate
    ↓ [Returns: translated_text]
[NEW] POST /api/v1/tts (2 parallel calls)
    ├─ TTS for original text (language: detected_language)
    └─ TTS for translated text (language: target_language)
    ↓
Frontend displays dual audio players
    ├─ Original audio player
    └─ Translated audio player
```

### 2.2 Module Integration

**Service Layer Pattern** (consistent with ASRService and TranslationService):

```python
# backend/services/tts_service.py
import asyncio
from edge_tts import Communicate
from pathlib import Path

class TTSService:
    def __init__(self, cache_dir: str = "tts_cache"):
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(exist_ok=True)
        self.service_ready = True

    async def synthesize(self, text: str, language: str, voice_name: Optional[str] = None) -> Dict[str, Any]:
        """Synthesize text to speech using edge-tts"""
        # Implementation details in implementation phase

# Global singleton
tts_service = TTSService()
```

**API Route** (in backend/api/routes.py):

```python
@router.post("/tts")
async def synthesize_speech(request: TTSRequest) -> TTSResponse:
    """Convert text to speech MP3 audio"""
    # Implementation details in implementation phase
```

### 2.3 Supported Languages

| Language              | Code  | Recommended Voice     |
| --------------------- | ----- | --------------------- |
| Chinese (Simplified)  | zh-CN | zh-CN-XiaoxuanNeural  |
| Chinese (Traditional) | zh-TW | zh-TW-HsiaoChenNeural |
| English (US)          | en-US | en-US-AriaNeural      |
| English (UK)          | en-GB | en-GB-RyanNeural      |
| Spanish               | es-ES | es-ES-AlvaroNeural    |
| French                | fr-FR | fr-FR-DeniseNeural    |
| German                | de-DE | de-DE-ConradNeural    |
| Japanese              | ja-JP | ja-JP-NanamiNeural    |
| Korean                | ko-KR | ko-KR-InJoonNeural    |
| Portuguese            | pt-BR | pt-BR-AntonioNeural   |
| Russian               | ru-RU | ru-RU-DmitryNeural    |
| Arabic                | ar-SA | ar-SA-AmmarNeural     |

---

## 3. API Specification

### 3.1 Endpoint: POST /api/v1/tts

**Base URL:** `http://localhost:8000/api/v1`

**Request Example:**

```bash
curl -X POST http://localhost:8000/api/v1/tts \
  -H "Content-Type: application/json" \
  -d '{
    "text": "你好世界",
    "language": "zh-CN"
  }'
```

### 3.2 Request Schema

```json
{
  "text": "你好世界，这是一个语音翻译测试。",
  "language": "zh-CN",
  "voice_name": "zh-CN-XiaoxuanNeural",
  "rate": 1.0
}
```

**Field Definitions:**

| Field        | Type   | Required | Constraints       | Example                | Default     |
| ------------ | ------ | -------- | ----------------- | ---------------------- | ----------- |
| `text`       | string | ✅       | 1-5000 chars      | "Hello world"          | -           |
| `language`   | string | ✅       | 2-10 chars (code) | "en-US", "zh-CN"       | -           |
| `voice_name` | string | ⭕       | Valid voice ID    | "zh-CN-XiaoxuanNeural" | Auto-select |
| `rate`       | float  | ⭕       | 0.5-2.0           | 1.5                    | 1.0         |

**Python Pydantic Model:**

```python
from pydantic import BaseModel, Field
from typing import Optional

class TTSRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=5000)
    language: str = Field(..., min_length=2, max_length=10)
    voice_name: Optional[str] = Field(default=None)
    rate: float = Field(default=1.0, ge=0.5, le=2.0)
```

### 3.3 Response Schema (Success - 200 OK)

```json
{
  "audio_url": "/uploads/tts_audio_abc123def456.mp3",
  "audio_path": "uploads/tts_audio_abc123def456.mp3",
  "text": "你好世界，这是一个语音翻译测试。",
  "language": "zh-CN",
  "duration_ms": 4200,
  "file_size_bytes": 67200,
  "voice_name": "zh-CN-XiaoxuanNeural"
}
```

**Response Model:**

```python
class TTSResponse(BaseModel):
    audio_url: str
    audio_path: str
    text: str
    language: str
    duration_ms: int
    file_size_bytes: int
    voice_name: str
```

### 3.4 Error Responses

#### 400 Bad Request - Invalid Input

```json
{
  "error": "invalid_request",
  "message": "Text cannot be empty",
  "status_code": 400
}
```

**Possible Errors:**

- `invalid_request` - Missing or malformed fields
- `text_empty` - Text field is empty
- `text_too_long` - Text exceeds 5000 characters
- `invalid_language` - Unsupported language code

#### 413 Payload Too Large - Text Exceeds Limit

```json
{
  "error": "text_too_long",
  "message": "Text exceeds maximum length of 5000 characters",
  "status_code": 413
}
```

#### 429 Too Many Requests - Rate Limited

```json
{
  "error": "rate_limited",
  "message": "Too many requests. Please wait before retrying.",
  "status_code": 429
}
```

#### 500 Internal Server Error - TTS Failed

```json
{
  "error": "tts_failed",
  "message": "Failed to synthesize speech: Network timeout",
  "status_code": 500
}
```

#### 503 Service Unavailable - External Service Down

```json
{
  "error": "service_unavailable",
  "message": "Microsoft TTS service temporarily unavailable",
  "status_code": 503
}
```

### 3.5 HTTP Status Codes

| Status | Meaning               | When                          |
| ------ | --------------------- | ----------------------------- |
| 200    | OK                    | TTS synthesis successful      |
| 400    | Bad Request           | Input validation fails        |
| 413    | Payload Too Large     | Text exceeds limit            |
| 429    | Too Many Requests     | Rate limit exceeded           |
| 500    | Internal Server Error | Server error during synthesis |
| 503    | Service Unavailable   | External TTS service down     |

---

## 4. Backend Implementation

### 4.1 Directory Structure

```
backend/
├── services/
│   ├── __init__.py
│   ├── asr_service.py          [Existing] Speech-to-text
│   ├── translation_service.py  [Existing] Translation
│   └── tts_service.py          [NEW] Text-to-speech
├── api/
│   ├── __init__.py
│   └── routes.py               [UPDATED] Add TTS endpoint
├── tts_cache/                  [NEW] TTS audio cache
│   ├── .gitkeep
│   └── (dynamically generated MP3s)
├── uploads/                    [Existing] User uploads
├── main.py                     [Existing] FastAPI app
├── requirements.txt            [UPDATED] Add edge-tts
└── debug_routes.py            [Existing] Debug utility
```

### 4.2 Dependencies

**Add to `backend/requirements.txt`:**

```
edge-tts==6.1.12
```

**No API keys, credentials, or configuration needed.**

### 4.3 Service Implementation Pattern

**File: `backend/services/tts_service.py`**

Structure (matching ASRService pattern):

```python
import asyncio
from pathlib import Path
from typing import Optional, Dict, Any
from edge_tts import Communicate
import hashlib

class TTSService:
    def __init__(self, cache_dir: str = "tts_cache"):
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(exist_ok=True)
        self.service_ready = True

    async def synthesize(self, text: str, language: str,
                        voice_name: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """
        Synthesize text to speech

        Returns:
            Dict with audio_path, duration, etc.
        """
        # Implementation in next phase

    def _get_cache_path(self, text: str, language: str) -> Path:
        """Generate deterministic cache file path"""
        # Use hash to avoid special characters in filenames
        hash_key = hashlib.md5(f"{text}_{language}".encode()).hexdigest()
        return self.cache_dir / f"tts_{hash_key}.mp3"

    def _estimate_duration(self, text: str) -> int:
        """Estimate audio duration in milliseconds"""
        # Rough estimate: 150 words per minute
        words = len(text.split())
        return int((words / 150) * 60 * 1000)

# Global singleton
tts_service = TTSService()
```

### 4.4 API Route Implementation

**File: `backend/api/routes.py` - Add to existing routes:**

```python
from pydantic import BaseModel, Field
from typing import Optional

class TTSRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=5000)
    language: str = Field(..., min_length=2, max_length=10)
    voice_name: Optional[str] = None
    rate: float = Field(default=1.0, ge=0.5, le=2.0)

class TTSResponse(BaseModel):
    audio_url: str
    audio_path: str
    text: str
    language: str
    duration_ms: int
    file_size_bytes: int
    voice_name: str

@router.post("/tts")
async def synthesize_speech(request: TTSRequest) -> TTSResponse:
    """Convert text to speech MP3 audio"""
    try:
        # Input validation
        if not request.text or len(request.text.strip()) == 0:
            return JSONResponse(
                status_code=400,
                content={"error": "text_empty", "message": "Text cannot be empty"}
            )

        if len(request.text) > 5000:
            return JSONResponse(
                status_code=413,
                content={"error": "text_too_long", "message": "Text exceeds 5000 characters"}
            )

        # Perform TTS synthesis
        result = await tts_service.synthesize(
            text=request.text,
            language=request.language,
            voice_name=request.voice_name
        )

        if result is None or "error" in result:
            return JSONResponse(
                status_code=500,
                content={"error": result.get("error", "TTS failed")}
            )

        return result

    except ValueError as e:
        return JSONResponse(
            status_code=400,
            content={"error": "invalid_request", "message": str(e)}
        )
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"error": "tts_failed", "message": str(e)}
        )
```

---

## 5. Frontend Integration

### 5.1 Current Pipeline (Stage 4)

```
Upload → ASR Transcription → Translation → Display Results
```

### 5.2 Enhanced Pipeline (Stage 5)

```
Upload → ASR → Translation → [NEW] TTS (x2) → Display with Audio Players
                                    ├─ Original language TTS
                                    └─ Target language TTS
```

### 5.3 Frontend Components

**New State Variables:**

```javascript
// TTS states
const [ttsResultOriginal, setTtsResultOriginal] = useState(null);
const [ttsResultTranslated, setTtsResultTranslated] = useState(null);
const [isGeneratingOriginalAudio, setIsGeneratingOriginalAudio] =
  useState(false);
const [isGeneratingTranslatedAudio, setIsGeneratingTranslatedAudio] =
  useState(false);
const [ttsError, setTtsError] = useState(null);

// Audio playback states
const [playingAudio, setPlayingAudio] = useState(null); // 'original' | 'translated' | null
const [audioTime, setAudioTime] = useState({ current: 0, duration: 0 });
```

**New Functions:**

```javascript
async function callTTSAPI(text, language, setIsGenerating, setResult) {
  setIsGenerating(true);
  setTtsError(null);
  try {
    const response = await fetch(`${API_BASE_URL}/api/v1/tts`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        text: text,
        language: language,
      }),
    });

    if (!response.ok) {
      const errorData = await response.json();
      throw new Error(errorData.message || "TTS failed");
    }

    const data = await response.json();
    setResult(data);
  } catch (error) {
    setTtsError(`Audio generation error: ${error.message}`);
    console.error("TTS Error:", error);
  } finally {
    setIsGenerating(false);
  }
}

function playAudio(audioUrl, audioType) {
  const audio = new Audio(audioUrl);
  audio.play();
  setPlayingAudio(audioType);

  audio.addEventListener("ended", () => {
    setPlayingAudio(null);
  });
}
```

**Auto-trigger TTS After Translation:**

```javascript
// In useEffect after translation completes
if (asrResult && translationResult) {
  // Automatically generate TTS for both original and translated text
  callTTSAPI(
    asrResult.transcription,
    asrResult.detected_language,
    setIsGeneratingOriginalAudio,
    setTtsResultOriginal
  );

  callTTSAPI(
    translationResult.translated_text,
    targetLanguage,
    setIsGeneratingTranslatedAudio,
    setTtsResultTranslated
  );
}
```

### 5.4 Audio Player UI

**Original Audio Player:**

```jsx
{
  ttsResultOriginal && (
    <div className="audio-player">
      <h4>Original Audio ({asrResult.detected_language})</h4>
      <button
        onClick={() => playAudio(ttsResultOriginal.audio_url, "original")}
      >
        ▶ Play
      </button>
      <a href={ttsResultOriginal.audio_url} download>
        ⬇ Download
      </a>
      <span>
        Duration: {(ttsResultOriginal.duration_ms / 1000).toFixed(1)}s
      </span>
    </div>
  );
}
```

**Translated Audio Player:**

```jsx
{
  ttsResultTranslated && (
    <div className="audio-player">
      <h4>Translated Audio ({targetLanguage})</h4>
      <button
        onClick={() => playAudio(ttsResultTranslated.audio_url, "translated")}
      >
        ▶ Play
      </button>
      <a href={ttsResultTranslated.audio_url} download>
        ⬇ Download
      </a>
      <span>
        Duration: {(ttsResultTranslated.duration_ms / 1000).toFixed(1)}s
      </span>
    </div>
  );
}
```

### 5.5 Loading States

```jsx
{
  isGeneratingOriginalAudio && <p>🔊 Generating original audio...</p>;
}
{
  isGeneratingTranslatedAudio && <p>🔊 Generating translated audio...</p>;
}
{
  ttsError && <p className="error">❌ {ttsError}</p>;
}
```

### 5.6 End-to-End User Flow

```
1. User uploads audio file
   └─ [Progress] Uploading... 50%

2. Backend processes ASR
   └─ [Progress] Transcribing...

3. Frontend shows transcription
   ├─ Original text displayed
   └─ Detected language shown

4. Frontend auto-calls translation
   └─ [Progress] Translating...

5. Translated text displayed
   └─ Target language shown

6. Frontend auto-calls TTS (2 parallel)
   ├─ [Progress] Generating original audio...
   └─ [Progress] Generating translated audio...

7. Audio players displayed
   ├─ Original: [▶] [⬇]
   └─ Translated: [▶] [⬇]

8. User can:
   ├─ Play original audio
   ├─ Play translated audio
   ├─ Download both
   └─ Copy text
```

---

## 6. Implementation Checklist

### Phase 1: Backend Setup (15 minutes)

- [ ] Add `edge-tts==6.1.12` to `backend/requirements.txt`
- [ ] Run `pip install -r backend/requirements.txt`
- [ ] Create `backend/tts_cache` directory

### Phase 2: Service Implementation (1-2 hours)

- [ ] Create `backend/services/tts_service.py`
  - [ ] Import edge_tts
  - [ ] Implement TTSService class
  - [ ] Implement synthesize() method
  - [ ] Add caching logic
  - [ ] Add error handling
- [ ] Update `backend/api/routes.py`
  - [ ] Import tts_service
  - [ ] Add Pydantic models (TTSRequest, TTSResponse)
  - [ ] Implement POST /api/v1/tts endpoint
  - [ ] Add error responses

### Phase 3: Frontend Integration (1-2 hours)

- [ ] Update `frontend/app/upload/page.js`
  - [ ] Add TTS state variables
  - [ ] Implement callTTSAPI function
  - [ ] Add auto-trigger after translation
  - [ ] Add error handling
- [ ] Create audio player UI
  - [ ] Original audio section
  - [ ] Translated audio section
  - [ ] Play/download buttons
  - [ ] Duration display
- [ ] Add loading states
  - [ ] Visual feedback during TTS generation
  - [ ] Error message display

### Phase 4: Testing & Verification (1 hour)

- [ ] Test TTS endpoint with curl
- [ ] Test end-to-end pipeline: Upload → ASR → Translate → TTS
- [ ] Test audio playback in browser
- [ ] Test error scenarios:
  - [ ] Empty text
  - [ ] Text too long
  - [ ] Invalid language
  - [ ] Network timeout
- [ ] Test languages: Chinese, English, Spanish
- [ ] Verify audio files saved to tts_cache

---

## 7. Performance Targets

| Metric                  | Target              | Notes                              |
| ----------------------- | ------------------- | ---------------------------------- |
| **TTS Response Time**   | <1s                 | Including network + synthesis      |
| **MP3 File Size**       | <500KB per sentence | Quality vs. bandwidth trade-off    |
| **Total Pipeline**      | <25s                | Upload → ASR → Translation → TTS   |
| **Concurrent Requests** | 10+                 | Multiple users simultaneously      |
| **Cache Hit Ratio**     | >60%                | Avoid re-synthesis for common text |

---

## 8. Caching Strategy

### 8.1 Cache Keys

Use MD5 hash of `text + language` to generate unique cache filenames:

```
Input:  ("Hello world", "en-US")
Hash:   md5("Hello world_en-US") = abc123def456
File:   tts_cache/tts_abc123def456.mp3
```

### 8.2 Cache Advantages

- ✅ Instant playback for repeated translations
- ✅ Reduced external API calls
- ✅ Lower latency on cache hits
- ✅ Bandwidth savings

### 8.3 Cache Management

- Cached files stored in `tts_cache/` directory
- Automatic cleanup: Remove files older than 30 days
- Manual cache clear: Delete `tts_cache/` and restart

---

## 9. Error Handling Strategy

### 9.1 Input Validation

```
Text length validation:
  - Min: 1 character
  - Max: 5000 characters
  - Empty: Reject with 400

Language validation:
  - Format: 2-10 character codes (e.g., zh-CN, en-US)
  - Invalid: Reject with 400
```

### 9.2 Network Resilience

```
Retry Logic:
  - On timeout: Retry up to 3 times
  - Exponential backoff: 1s, 2s, 4s
  - Final failure: Return 503 Service Unavailable

Timeout:
  - Per-request: 30 seconds
  - Total: 60 seconds
```

### 9.3 Graceful Degradation

```
Scenario: TTS service unavailable
  → ASR + Translation work normally
  → TTS section shows error message
  → User can still view transcription + translation
  → User sees: "Audio generation temporarily unavailable"
```

---

## 10. Future Enhancements (Post-MVP)

### Phase 2 Improvements:

- [ ] Voice selection UI (multiple voice options)
- [ ] Speed adjustment (0.5x, 1x, 1.5x, 2x)
- [ ] Parallel audio playback (original + translated simultaneously)
- [ ] Wave form visualization
- [ ] Subtitle synchronization (highlight text during playback)
- [ ] Batch download (all audio as ZIP)
- [ ] Audio format options (MP3, WAV, OGG)

### Phase 3 (Production):

- [ ] Redis caching (distributed)
- [ ] CDN delivery (for audio files)
- [ ] User-specific quotas
- [ ] Audio quality presets
- [ ] Usage analytics

---

## 11. Success Criteria

✅ **Stage 5 Complete When:**

1. **Backend:**

   - [ ] TTSService implemented and working
   - [ ] POST /api/v1/tts endpoint responsive
   - [ ] edge-tts library integrated
   - [ ] Error handling comprehensive
   - [ ] All response schemas match spec

2. **Frontend:**

   - [ ] Audio players display correctly
   - [ ] Play/pause/download work
   - [ ] Auto-trigger TTS after translation
   - [ ] Loading states visible
   - [ ] Error messages user-friendly

3. **Testing:**

   - [ ] Manual end-to-end test passes
   - [ ] Multiple language pairs verified
   - [ ] Error scenarios tested
   - [ ] No console errors
   - [ ] Browser audio playback confirmed

4. **Documentation:**
   - [ ] README updated with TTS info
   - [ ] API documented in code comments
   - [ ] Environment setup documented

---

## Appendix A: Audio Output Examples

**Sentence:** "你好，这是一个测试。"

| Language        | Duration | File Size |
| --------------- | -------- | --------- |
| Chinese (zh-CN) | 2.8s     | 45KB      |
| English (en-US) | 3.2s     | 52KB      |
| Spanish (es-ES) | 3.5s     | 56KB      |

---

**Document Status:** ✅ Design Complete - Ready for Implementation  
**Next Step:** Begin Phase 1 (Backend Setup)
