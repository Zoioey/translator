# API Specification (Frozen) - Stage 5.5 MVP

**Date:** 2026-05-30  
**Version:** 1.0.0  
**Status:** FROZEN (No breaking changes allowed)

---

## API Overview

| Endpoint            | Method | Purpose                      | Status              |
| ------------------- | ------ | ---------------------------- | ------------------- |
| `/health`           | GET    | Health check                 | ✓ Working           |
| `/api/v1/upload`    | POST   | Audio file upload            | ✓ Working           |
| `/api/v1/asr`       | POST   | Speech-to-text transcription | ✓ Working           |
| `/api/v1/translate` | POST   | Text translation             | ✓ Working           |
| `/api/v1/tts`       | POST   | Text-to-speech synthesis     | ⚠ Blocked (network) |

---

## Endpoint: GET /health

### Purpose

Health check for backend service availability

### Request

```
GET /health HTTP/1.1
```

### Response (200 OK)

```json
{
  "status": "healthy",
  "message": "Speech Translator API is running"
}
```

### Response Time

- Typical: <100ms

### Error Handling

- **No errors:** Always returns 200

---

## Endpoint: POST /api/v1/upload

### Purpose

Upload audio file for processing

### Request Format

```
POST /api/v1/upload HTTP/1.1
Content-Type: multipart/form-data

file=<binary audio data>
```

### Supported Formats

- `.mp3` - MPEG Audio Layer III
- `.wav` - Waveform Audio File Format
- `.m4a` - MPEG-4 Audio

### Request Constraints

- **Max file size:** (No limit enforced, OS dependent)
- **Required:** file field
- **One file per request**

### Response (200 OK)

```json
{
  "filename": "test_audio.mp3",
  "filepath": "uploads\\test_audio.mp3",
  "size": 18000
}
```

### Error Responses

**400 Bad Request** - Invalid file type

```json
{
  "error": "File type not supported. Allowed types: .m4a, .wav, .mp3"
}
```

### Response Time

- Typical: 1-5 seconds (depends on file size)

### Test Command

```bash
curl -X POST -F "file=@audio.mp3" http://localhost:8000/api/v1/upload
```

---

## Endpoint: POST /api/v1/asr

### Purpose

Transcribe audio file to text using faster-whisper with automatic language detection

### Request Format

```
POST /api/v1/asr HTTP/1.1
Content-Type: application/json
```

### Query Parameters

| Parameter  | Type   | Required | Description                                    |
| ---------- | ------ | -------- | ---------------------------------------------- |
| `filepath` | string | YES      | Path to audio file (e.g., `uploads/audio.mp3`) |

### Request Example

```
POST /api/v1/asr?filepath=uploads/test_audio.mp3
```

### Response (200 OK)

```json
{
  "transcription": "hello world",
  "detected_language": "en",
  "language_probability": 0.95,
  "duration": 3.5,
  "filepath": "uploads/test_audio.mp3"
}
```

### Response Fields

- **transcription** (string): Detected speech text
- **detected_language** (string): ISO 639-1 language code (e.g., "en", "zh")
- **language_probability** (float): Confidence score (0-1)
- **duration** (float): Audio duration in seconds
- **filepath** (string): Original file path

### Error Responses

**404 Not Found** - File not found

```json
{
  "error": "File not found: uploads/nonexistent.wav"
}
```

**400 Bad Request** - Invalid file path (security)

```json
{
  "error": "Invalid file path. File must be in uploads directory."
}
```

**500 Internal Server Error** - ASR processing error

```json
{
  "error": "ASR processing error: [error details]"
}
```

### Response Time

- First call: 20-30 seconds (model loading)
- Subsequent calls: 2-10 seconds (depends on audio length)

### Test Command

```bash
curl -X POST "http://localhost:8000/api/v1/asr?filepath=uploads/test_audio.mp3"
```

---

## Endpoint: POST /api/v1/translate

### Purpose

Translate text from source language to target language using deep-translator

### Request Format

```
POST /api/v1/translate HTTP/1.1
Content-Type: application/json
```

### Request Body

```json
{
  "text": "hello world",
  "source_language": "en",
  "target_language": "zh"
}
```

### Request Fields

| Field               | Type   | Required | Constraints       | Example            |
| ------------------- | ------ | -------- | ----------------- | ------------------ |
| **text**            | string | YES      | 1-5000 characters | "hello world"      |
| **source_language** | string | YES      | 2-5 characters    | "en", "zh", "auto" |
| **target_language** | string | YES      | 2-5 characters    | "zh", "en", "es"   |

### Supported Languages

- Over 100 languages
- Language codes: ISO 639-1 (en, zh, fr, etc.)
- Special: `source_language: "auto"` for auto-detection (if not used by translation service)

### Response (200 OK)

```json
{
  "original_text": "hello world",
  "translated_text": "你好世界",
  "source_language": "en",
  "target_language": "zh"
}
```

### Error Responses

**400 Bad Request** - Empty text

```json
{
  "error": "Text cannot be empty"
}
```

**400 Bad Request** - Text too long (>5000 chars)

```json
{
  "error": "Text exceeds maximum length of 5000 characters"
}
```

**422 Unprocessable Entity** - Validation error

```json
{
  "detail": [
    {
      "type": "string_too_short",
      "loc": ["body", "text"],
      "msg": "String should have at least 1 character"
    }
  ]
}
```

**500 Internal Server Error** - Translation failed

```json
{
  "error": "Translation processing error: [error details]"
}
```

### Response Time

- Typical: 2-5 seconds (network API call)

### Test Command

```bash
curl -X POST http://localhost:8000/api/v1/translate \
  -H "Content-Type: application/json" \
  -d '{"text":"hello","source_language":"en","target_language":"zh"}'
```

---

## Endpoint: POST /api/v1/tts

### Purpose

Generate speech audio from text using edge-tts (Microsoft Text-to-Speech)

### Request Format

```
POST /api/v1/tts HTTP/1.1
Content-Type: application/json
```

### Request Body

```json
{
  "text": "你好世界",
  "language": "zh-CN"
}
```

### Request Fields

| Field        | Type   | Required | Constraints       | Example                |
| ------------ | ------ | -------- | ----------------- | ---------------------- |
| **text**     | string | YES      | 1-5000 characters | "你好世界"             |
| **language** | string | YES      | 2-5 characters    | "zh-CN", "en-US", "en" |

### Supported Languages (Sample)

- Chinese: `zh`, `zh-CN`, `zh-TW`
- English: `en`, `en-US`, `en-GB`
- Spanish: `es`
- French: `fr`
- 100+ additional languages supported

### Response (200 OK)

```json
{
  "audio_path": "tts_cache/tts_a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6.mp3",
  "language": "zh-CN"
}
```

### Response Fields

- **audio_path** (string): Path to generated MP3 file (relative to backend)
- **language** (string): Language used for synthesis

### Error Responses

**400 Bad Request** - Empty text

```json
{
  "error": "Text cannot be empty"
}
```

**422 Unprocessable Entity** - Validation error

```json
{
  "detail": [
    {
      "type": "string_too_short",
      "loc": ["body", "text"],
      "msg": "String should have at least 1 character"
    }
  ]
}
```

**500 Internal Server Error** - TTS synthesis error

```json
{
  "error": "TTS synthesis failed: [error details]"
}
```

### Response Time

- First call (cache miss): 5-15 seconds (network dependent)
- Cached call: 0.1-0.5 seconds

### File Delivery

- Audio file URL: `http://localhost:8000/{audio_path}`
- Format: MP3
- Browser playback: ✓ Supported in all modern browsers

### Test Command

```bash
curl -X POST http://localhost:8000/api/v1/tts \
  -H "Content-Type: application/json" \
  -d '{"text":"hello world","language":"en"}'
```

---

## Response Formats

### Success Response Format

```json
{
  "field1": "value",
  "field2": 123,
  ...
}
```

- HTTP Status: 200 OK

### Validation Error Format

```json
{
  "detail": [
    {
      "type": "error_type",
      "loc": ["body", "field_name"],
      "msg": "Human-readable error message",
      "input": "user_input",
      "ctx": { "constraint": "value" }
    }
  ]
}
```

- HTTP Status: 422 Unprocessable Entity

### Business Logic Error Format

```json
{
  "error": "Human-readable error message"
}
```

- HTTP Status: 400, 404, 500 (varies by error)

---

## HTTP Status Codes Reference

| Code    | Meaning               | Use Case                            |
| ------- | --------------------- | ----------------------------------- |
| **200** | OK                    | Request succeeded                   |
| **400** | Bad Request           | Invalid input, business logic error |
| **404** | Not Found             | File/resource not found             |
| **422** | Unprocessable Entity  | Validation error (Pydantic)         |
| **500** | Internal Server Error | Server-side exception               |

---

## CORS Configuration

### Allowed Origins

```
Access-Control-Allow-Origins: *
```

### Allowed Methods

```
Access-Control-Allow-Methods: *
```

### Allowed Headers

```
Access-Control-Allow-Headers: *
```

### Current Status

✓ CORS enabled for all origins (suitable for MVP/local development)

---

## Rate Limiting

- **Current:** None
- **Recommendation:** Implement per-IP rate limiting in Stage 6+

---

## Authentication

- **Current:** None
- **Recommendation:** Implement in Stage 6+ if production deployment required

---

## API Versioning

- **Current Version:** 1.0.0
- **Version Prefix:** `/api/v1/`
- **Versioning Strategy:** URI prefix versioning

---

## Changes Prohibited Until Next Review

After this freeze, the following changes are prohibited without a new API version:

### FORBIDDEN Changes

- ❌ Remove request field
- ❌ Remove response field
- ❌ Change field type
- ❌ Change field constraints (length, format, etc.)
- ❌ Rename endpoint
- ❌ Change HTTP method
- ❌ Change status codes for existing scenarios

### ALLOWED Changes (Non-Breaking)

- ✓ Add optional request field (with default)
- ✓ Add new response field
- ✓ Add new endpoint
- ✓ Increase constraint limits (e.g., max_length)
- ✓ Improve error messages
- ✓ Add new error scenarios

---

## API Testing Checklist

### Before Production Deployment

- [ ] All endpoints tested with valid input
- [ ] All error scenarios tested
- [ ] Response times measured
- [ ] CORS headers verified
- [ ] Rate limiting tested (if enabled)
- [ ] Authentication tested (if enabled)
- [ ] File upload with various formats
- [ ] Large file handling
- [ ] Concurrent requests

---

## Implementation Status

| Endpoint        | Implemented | Tested | Status                   |
| --------------- | ----------- | ------ | ------------------------ |
| GET /health     | ✓           | ✓      | FROZEN                   |
| POST /upload    | ✓           | ✓      | FROZEN                   |
| POST /asr       | ✓           | ✓      | FROZEN                   |
| POST /translate | ✓           | ✓      | FROZEN                   |
| POST /tts       | ✓           | ⚠      | FROZEN (network blocked) |

---

## Documentation

### OpenAPI/Swagger

- **Endpoint:** `http://localhost:8000/openapi.json`
- **UI:** `http://localhost:8000/docs`
- **ReDoc:** `http://localhost:8000/redoc`
- **Status:** ✓ Auto-generated by FastAPI

---

**API Specification Frozen:** 2026-05-30  
**Version:** 1.0.0  
**Next Review:** Stage 6 (UI Optimization)
