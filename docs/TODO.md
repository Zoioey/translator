# Speech Translator - Development TODO

## Current Status Overview

- **Project Stage:** 5 Complete ✅
- **Blocking Issue:** NONE - All pipelines functional
- **ASR Engine:** faster-whisper (fully functional, multilingual)
- **Translation:** deep-translator (free, fully functional)
- **TTS:** edge-tts (fully implemented, MVP mode)
- **Next Action:** Stage 6 UI Optimization or User Testing

---

## Current Blocking Issue: NONE ✅

**Completed Stages (1-5):** All working with full pipeline
**Next Stage (6):** UI Optimization ready to begin

---

## Stage 4: Translation Implementation [COMPLETE ✅]

### [COMPLETED] Translation Integration

**Priority:** ✅ COMPLETE AND TESTED
**Implementation:**

- [x] deep-translator integrated
- [x] POST /api/v1/translate endpoint working
- [x] Language code mapping implemented
- [x] Error handling complete
- [x] Pydantic models defined
- [x] Frontend integration working

---

## Stage 5: Text-to-Speech Implementation [COMPLETE ✅]

### [COMPLETED] Implement TTS Backend Service

**Status:** ✅ COMPLETE
**File:** `backend/services/tts_service.py`

- [x] Create TTSService class (matches ASRService pattern)
- [x] Implement synthesize() async method
- [x] Add MP3 file caching (MD5-based)
- [x] Error handling for network failures
- [x] Singleton instantiation at module level

### [COMPLETED] Create TTS API Endpoint

**Status:** ✅ COMPLETE
**File:** `backend/api/routes.py`
**Endpoint:** `POST /api/v1/tts`

- [x] Request validation (Pydantic)
- [x] Response format with audio_path
- [x] Error handling

### [COMPLETED] Update Frontend for Audio Playback

**Status:** ✅ COMPLETE
**File:** `frontend/app/upload/page.js`

- [x] Add TTS state management
- [x] Auto-trigger TTS after translation completes
- [x] HTML5 audio player integration
- [x] Display translated text
- [x] Loading states
- [x] Error handling for TTS failures

### [COMPLETED] Test TTS Pipeline

**Status:** ✅ TESTED
**Checklist:**

- [x] Backend TTS endpoint responds
- [x] Chinese & English language support working
- [x] Audio files saved to tts_cache/
- [x] Frontend displays audio players
- [x] Error scenarios handled gracefully

---

## Stage 6: UI Optimization & Integration [NOT STARTED]

### [TODO] Complete End-to-End Flow

**Priority:** 🟡 HIGH
**Effort:** 2-3 hours
**Type:** Integration & testing
**Checklist:**

- [ ] Test full flow: Upload → ASR → Translate → TTS
- [ ] Verify all results display correctly
- [ ] Test error scenarios at each stage
- [ ] Check performance (should be <30s total)

### [TODO] Enhance UI/UX

**Priority:** 🟢 MEDIUM
**Effort:** 2-3 hours
**Type:** Frontend enhancement
**Tasks:**

- [ ] Add progress indicators for long operations
- [ ] Improve error message display
- [ ] Add result copy-to-clipboard buttons
- [ ] Enhance styling consistency
- [ ] Add loading skeletons
- [ ] Responsive design testing

### [TODO] Add Stage Progress Logging

**Priority:** 🟢 MEDIUM
**Effort:** 1-2 hours
**Type:** Frontend feature
**Requirements:**

- [ ] Create log display component
- [ ] Show status of each stage (processing, complete, error)
- [ ] Display timestamps
- [ ] Optional: Copy logs to clipboard

### [TODO] Language Selection UI

**Priority:** 🟢 MEDIUM
**Effort:** 1 hour
**Type:** Frontend
**Tasks:**

- [ ] Create language selector dropdown
- [ ] Populate with supported languages
- [ ] Remember user's last selection (localStorage)
- [ ] Style consistently

---

## Stage 7: Desktop App with Tauri [NOT STARTED]

### [TODO] Prepare Tauri Configuration

**Priority:** 🟢 MEDIUM
**Effort:** 2 hours
**Type:** Setup & configuration
**Tasks:**

- [ ] Install Tauri CLI
- [ ] Initialize Tauri project
- [ ] Configure tauri.conf.json
- [ ] Set window dimensions and properties
- [ ] Review build settings

### [TODO] Setup Frontend Build Integration

**Priority:** 🟢 MEDIUM
**Effort:** 1 hour
**Type:** Build configuration
**Tasks:**

- [ ] Update Next.js build config for Tauri
- [ ] Configure output directory
- [ ] Test Next.js build process

### [TODO] Backend Process Management

**Priority:** 🟡 HIGH
**Effort:** 3-4 hours
**Type:** Tauri integration
**Requirements:**

- [ ] Create Tauri command to start FastAPI
- [ ] Manage process lifecycle (start/stop/restart)
- [ ] Handle process logging
- [ ] Error recovery on process failure
- [ ] Embed FastAPI in final build (optional: PyInstaller)

### [TODO] Build & Package Desktop App

**Priority:** 🟡 HIGH
**Effort:** 2 hours
**Type:** Packaging
**Platforms:**

- [ ] Build for Windows (.exe)
- [ ] Test Windows build
- [ ] Optional: Build for macOS
- [ ] Optional: Build for Linux
- [ ] Setup auto-update mechanism

### [TODO] Tauri Testing

**Priority:** 🟡 HIGH
**Effort:** 2 hours
**Type:** QA
**Checklist:**

- [ ] Test app startup
- [ ] Test app shutdown
- [ ] Verify backend process lifecycle
- [ ] Test all features in packaged app
- [ ] Check file paths work correctly
- [ ] Memory/CPU usage monitoring

---

## Technical Debt & Improvements [FUTURE]

### [NICE-TO-HAVE] Add Unit Tests

**Priority:** 🔵 LOW
**Effort:** 4-6 hours
**Type:** Testing
**Items:**

- [ ] Backend API endpoint tests
- [ ] Translation service mock tests
- [ ] Frontend component tests
- [ ] End-to-end integration tests

### [NICE-TO-HAVE] Add Logging System

**Priority:** 🔵 LOW
**Effort:** 2 hours
**Type:** Infrastructure
**Tasks:**

- [ ] Setup Python logging in backend
- [ ] Add request/response logging
- [ ] Add execution time logging
- [ ] Implement log rotation

### [NICE-TO-HAVE] Add Database

**Priority:** 🔵 LOW
**Effort:** 6-8 hours
**Type:** Backend enhancement
**When:** After MVP complete
**Consider:**

- [ ] SQLite for simplicity
- [ ] PostgreSQL for production
- [ ] Store translation history
- [ ] User preferences

### [NICE-TO-HAVE] Add Caching

**Priority:** 🔵 LOW
**Effort:** 2-3 hours
**Type:** Performance
**Options:**

- [ ] Cache translation results
- [ ] Cache TTS audio generation
- [ ] In-memory cache vs Redis

### [NICE-TO-HAVE] Add Batch Processing

**Priority:** 🔵 LOW
**Effort:** 4 hours
**Type:** Feature
**Capability:**

- [ ] Process multiple files
- [ ] Async task queue
- [ ] Progress tracking for batch jobs

### [NICE-TO-HAVE] Add Real-time Progress via WebSocket

**Priority:** 🔵 LOW
**Effort:** 4-6 hours
**Type:** Enhancement
**Benefit:**

- [ ] Real-time progress updates
- [ ] Cancel long-running operations
- [ ] Better UX for slow networks

---

## Environment/System Requirements

### Must Install Before Continuing Development

**ffmpeg** (CRITICAL)

```bash
# Windows (using Chocolatey)
choco install ffmpeg

# OR download from https://ffmpeg.org/download.html
# Then add to PATH
```

**Python Environment**

- Python 3.8+ (currently using 3.11.8) ✅
- All packages in requirements.txt ✅ (except ffmpeg)

**Node.js Environment**

- Node 18+ ✅
- npm ✅

### Configuration Files Needed

**API Keys / Environment Variables:**

```bash
# .env.local (frontend)
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000

# .env or environment variables (backend)
GOOGLE_TRANSLATE_KEY=<your-api-key>  # Stage 4
PORT=8000  # Optional, defaults to 8000
```

---

## Testing Checklist Before Each Stage

### Pre-Development Verification

- [ ] Backend runs: `cd backend && python main.py`
- [ ] Frontend runs: `cd frontend && npm run dev`
- [ ] Health endpoint responds
- [ ] Can access http://localhost:3000

### Post-Feature Testing

- [ ] Feature works as designed
- [ ] No errors in browser console
- [ ] No errors in terminal output
- [ ] All endpoints documented in openapi.json
- [ ] Error cases handled gracefully

---

## Documentation Maintenance

After each stage:

- [ ] Update PROJECT_STATE.md with new status
- [ ] Add entries to DEVLOG.md
- [ ] Update this TODO.md with completed items
- [ ] Update ARCHITECTURE.md if structure changes

---

## Session Management Notes

**Context Window Warning:**

- Token limit approaching: ~200k tokens
- Large files created: PROJECT_STATE.md, ARCHITECTURE.md, DEVLOG.md
- Next developer should review these files before resuming

**File Locations (Long-term Memory):**

1. PROJECT_STATE.md - Current status
2. ARCHITECTURE.md - System design
3. DEVLOG.md - What was done and learned
4. TODO.md - This file, what to do next

---

## Quick Start for Next Developer

1. Read PROJECT_STATE.md (5 min)
2. Read ARCHITECTURE.md (10 min)
3. Review DEVLOG.md for context (10 min)
4. Check ffmpeg installation status
5. If ffmpeg missing → install it
6. If ffmpeg installed → test ASR endpoint with real audio
7. If ASR works → proceed to Stage 4 (Translation)
8. Follow this TODO.md for next tasks

**Current Blocker:** ffmpeg not installed
**Current Status:** Stage 3A complete (code), blocked by environment
**Estimated Time to Unblock:** 15-20 minutes (install ffmpeg)
**Estimated Time to Next Stage:** 2-3 hours (Stage 4 translation)
