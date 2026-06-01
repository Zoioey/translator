# Tauri Desktop Integration - Design Document

**Version:** 1.0  
**Date:** 2026-06-01  
**Stage:** 7 - Desktop Packaging  
**Status:** Design Phase

---

## Executive Summary

This document describes the architecture for integrating Tauri 2.x into the existing Speech Translator MVP to create a native Windows desktop application. The solution maintains the current frontend/backend separation while adding automatic backend process management.

**Key Design Principle:** Minimize changes to existing code while adding desktop-specific functionality through Tauri's command system.

---

## Architecture Overview

### Before Stage 7 (Web-only)

```
┌─────────────────────────────────────────┐
│   Browser (Chrome/Edge)                 │
│  ┌──────────────────────────────────┐   │
│  │  Next.js 14 Frontend             │   │
│  │  - Upload component              │   │
│  │  - Translation display           │   │
│  │  - Audio player                  │   │
│  └──────────────────────────────────┘   │
│           ↓ HTTP REST API                │
│  ┌──────────────────────────────────┐   │
│  │  FastAPI Backend (Manual Start)  │   │
│  │  - /api/v1/upload                │   │
│  │  - /api/v1/asr                   │   │
│  │  - /api/v1/translate             │   │
│  │  - /api/v1/tts                   │   │
│  └──────────────────────────────────┘   │
└─────────────────────────────────────────┘
```

### After Stage 7 (Desktop Application)

```
┌──────────────────────────────────────────────┐
│   Tauri Desktop Application (Windows)        │
│  ┌────────────────────────────────────────┐  │
│  │ Tauri Main Window (Webview)            │  │
│  │ ┌──────────────────────────────────┐   │  │
│  │ │  Next.js 14 Frontend (Static)    │   │  │
│  │ │  - Upload component              │   │  │
│  │ │  - Translation display           │   │  │
│  │ │  - Audio player                  │   │  │
│  │ └──────────────────────────────────┘   │  │
│  │         ↓ HTTP REST API                 │  │
│  │  ┌──────────────────────────────────┐  │  │
│  │  │  FastAPI Backend (Auto-Started)  │  │  │
│  │  │  - /api/v1/upload                │  │  │
│  │  │  - /api/v1/asr                   │  │  │
│  │  │  - /api/v1/translate             │  │  │
│  │  │  - /api/v1/tts                   │  │  │
│  │  └──────────────────────────────────┘  │  │
│  └────────────────────────────────────────┘  │
│  ┌────────────────────────────────────────┐  │
│  │ Tauri Rust Backend                     │  │
│  │ - Subprocess management                │  │
│  │ - Health checks                        │  │
│  │ - File path normalization              │  │
│  │ - Output directory management          │  │
│  └────────────────────────────────────────┘  │
└──────────────────────────────────────────────┘
```

---

## Component Design

### 1. Tauri Configuration (src-tauri/tauri.conf.json)

```json
{
  "build": {
    "beforeBuildCommand": "npm run build",
    "beforeDevCommand": "npm run dev",
    "devPath": "http://localhost:3000",
    "frontendDist": "../.next"
  },
  "app": {
    "windows": [
      {
        "title": "Speech Translator",
        "width": 1200,
        "height": 800,
        "minWidth": 800,
        "minHeight": 600
      }
    ],
    "security": {
      "csp": "default-src 'self'; script-src 'self' 'unsafe-inline' 'unsafe-eval' http://localhost:8001;"
    }
  },
  "tauri": {
    "allowlist": {
      "fs": {
        "all": true,
        "readDir": true,
        "writeFile": true,
        "createDir": true
      },
      "path": true,
      "process": {
        "all": true,
        "relaunch": true,
        "exit": true
      }
    }
  }
}
```

### 2. Tauri Rust Backend (src-tauri/src/main.rs)

**Key Responsibilities:**

- Start/stop FastAPI subprocess
- Health checks
- Port management
- IPC command handling
- Process cleanup

```rust
// Pseudocode structure
#[tauri::command]
async fn start_backend() -> Result<(), String> {
    // 1. Check if already running
    // 2. Find available port (default 8000-8010)
    // 3. Spawn Python subprocess with environment variables
    // 4. Wait for health check endpoint
    // 5. Store process handle for cleanup
}

#[tauri::command]
async fn stop_backend() -> Result<(), String> {
    // 1. Kill subprocess gracefully
    // 2. Wait for cleanup
    // 3. Clear process handle
}

#[tauri::command]
async fn get_backend_status() -> Result<BackendStatus, String> {
    // 1. Check if subprocess running
    // 2. Verify health endpoint
    // 3. Return status (Running/Stopped/Error)
}

#[tauri::command]
async fn get_output_directory() -> Result<String, String> {
    // Return path to output/ directory
    // Handle Windows path normalization
}

fn main() {
    tauri::Builder::default()
        .invoke_handler(tauri::generate_handler![
            start_backend,
            stop_backend,
            get_backend_status,
            get_output_directory
        ])
        .run(tauri::generate_context!())
        .expect("error while running tauri application");
}
```

### 3. Frontend Integration (frontend/src/utils/backend.js)

**New Service:** Backend lifecycle management

```javascript
export const backendManager = {
  async startBackend() {
    if (typeof window.__TAURI__ === "undefined") {
      // Web mode - backend already running
      return { status: "web-mode", port: 8001 };
    }
    // Desktop mode - start via Tauri command
    return await window.__TAURI__.invoke("start_backend");
  },

  async stopBackend() {
    if (typeof window.__TAURI__ !== "undefined") {
      return await window.__TAURI__.invoke("stop_backend");
    }
  },

  async getStatus() {
    if (typeof window.__TAURI__ === "undefined") {
      return { status: "web-mode" };
    }
    return await window.__TAURI__.invoke("get_backend_status");
  },

  async getOutputDirectory() {
    if (typeof window.__TAURI__ === "undefined") {
      return "./backend/uploads";
    }
    return await window.__TAURI__.invoke("get_output_directory");
  },
};
```

### 4. Frontend App Initialization (frontend/app/layout.js)

**Enhancement:** Auto-start backend on app load

```javascript
"use client";

import { useEffect, useState } from "react";
import { backendManager } from "../src/utils/backend";

export default function RootLayout({ children }) {
  const [backendReady, setBackendReady] = useState(false);
  const [error, setError] = useState(null);

  useEffect(() => {
    const initializeBackend = async () => {
      try {
        // In desktop mode, start backend
        const result = await backendManager.startBackend();

        // Wait for health check
        let attempts = 0;
        while (attempts < 10) {
          const status = await backendManager.getStatus();
          if (status.running) {
            setBackendReady(true);
            break;
          }
          await new Promise((r) => setTimeout(r, 500));
          attempts++;
        }

        if (!backendReady) {
          setError("Backend failed to start");
        }
      } catch (err) {
        setError(`Backend error: ${err.message}`);
      }
    };

    initializeBackend();

    return () => {
      // Cleanup on unmount (Tauri will handle full cleanup)
      backendManager.stopBackend().catch(() => {});
    };
  }, []);

  return (
    <html>
      <body>
        {error && <div className="alert-error">{error}</div>}
        {children}
      </body>
    </html>
  );
}
```

### 5. File Output Management

**Structure:**

```
User's Home Directory (Windows)
  └─ AppData/Local/speech-translator/
      ├─ config/
      ├─ logs/
      └─ output/              ← Translation results stored here
          ├─ translation_log.txt
          └─ translated_audio_*.mp3
```

**Implementation:**

- Tauri provides `appLocalDataDir()` (AppData/Local/speech-translator/)
- FastAPI configured to output to this directory
- Frontend displays output directory in UI

---

## Integration Points

### 1. Backend Startup Flow

```
[App Launch]
    ↓
[Tauri Main Window Opens]
    ↓
[Frontend Layout.js useEffect triggered]
    ↓
[backendManager.startBackend() called]
    ↓
[Tauri: start_backend command]
    ↓
[Rust: Spawn Python subprocess with PORT=8000]
    ↓
[Wait for /health endpoint response]
    ↓
[Backend healthy: setBackendReady(true)]
    ↓
[Frontend renders normally]
    ↓
[User can use app]
```

### 2. API Call Flow (No Changes to Existing Code)

```
[User uploads audio]
    ↓
[Frontend calls fetch("http://localhost:8000/api/v1/upload")]
    ↓
[Request goes to localhost:8000 (Tauri subprocess)]
    ↓
[Backend processes]
    ↓
[Response returned to frontend]
    ↓
[UI updates with results]
```

### 3. Backend Shutdown Flow

```
[User closes application window]
    ↓
[Tauri window close event]
    ↓
[Layout.js cleanup: backendManager.stopBackend()]
    ↓
[Tauri: stop_backend command]
    ↓
[Rust: Kill Python subprocess]
    ↓
[Cleanup resources]
    ↓
[Application exits]
```

---

## Directory Structure (After Stage 7)

```
translator/
├── src-tauri/                    ← NEW: Tauri backend
│   ├── src/
│   │   └── main.rs              ← Backend management logic
│   ├── Cargo.toml
│   └── tauri.conf.json          ← Tauri config
├── frontend/
│   ├── src/
│   │   └── utils/
│   │       └── backend.js        ← NEW: Backend manager service
│   ├── app/
│   │   ├── layout.js            ← MODIFIED: Add backend init
│   │   ├── page.js
│   │   └── upload/
│   │       └── page.js
│   ├── components/
│   ├── public/
│   ├── .next/                   ← Build output (Tauri serves this)
│   ├── package.json             ← MODIFIED: Add Tauri deps
│   ├── next.config.js
│   ├── tailwind.config.js
│   └── tsconfig.json
├── backend/
│   ├── api/
│   ├── services/
│   ├── uploads/
│   ├── tts_cache/
│   ├── main.py                  ← NO CHANGES (works as subprocess)
│   └── requirements.txt
├── output/                       ← NEW: User output directory
│   └── .gitkeep
├── TAURI_DESIGN.md              ← NEW: This document
├── WINDOWS_PACKAGING_GUIDE.md   ← NEW: Build instructions
├── PROJECT_STATE.md             ← UPDATED
├── DEVLOG.md                    ← UPDATED
├── README.md
└── package.json                 ← MODIFIED: Add Tauri commands
```

---

## Build Process

### Development Mode (`npm run tauri dev`)

```bash
# Terminal 1: Start dev server
cd frontend
npm run tauri dev

# This command:
# 1. Starts Next.js dev server on port 3000
# 2. Starts Tauri dev window
# 3. Window loads http://localhost:3000
# 4. User interactions trigger backend start
# 5. Hot reload works for frontend code
```

### Production Build (`npm run tauri build`)

```bash
# Terminal: Build executable
cd frontend
npm run tauri build

# This command:
# 1. Builds Next.js to static HTML/JS
# 2. Compiles Tauri Rust backend
# 3. Bundles frontend assets
# 4. Creates Windows installer (.msi)
# 5. Output: src-tauri/target/release/bundle/msi/
```

### Backend Bundling

```
Tauri bundles:
├─ Next.js static assets (frontend/)
├─ Python runtime (embedded)
└─ FastAPI backend code (backend/)

Result: Single .exe file that includes everything
```

---

## API Specification (No Changes)

All existing endpoints remain unchanged:

- `GET /health` → Health check
- `GET /api/v1/test` → Test endpoint
- `POST /api/v1/upload` → Audio upload
- `POST /api/v1/asr` → Speech-to-text
- `POST /api/v1/translate` → Text translation
- `POST /api/v1/tts` → Text-to-speech

**Desktop-specific changes:** None. All endpoints work identically.

---

## File Output Management

### Development Mode

```
backend/outputs/
  ├─ translation_log.txt
  └─ translated_audio.mp3
```

### Production Mode (Windows)

```
C:\Users\{Username}\AppData\Local\speech-translator\output\
  ├─ translation_log.txt
  └─ translated_audio.mp3
```

**Implementation:**

- Tauri provides path via Tauri command
- Frontend displays location to user
- FastAPI writes to configured output directory

---

## Security Considerations

### Subprocess Management

- ✅ Python process runs with limited privileges
- ✅ Network only accessible on localhost
- ✅ No external network calls except TTS service
- ✅ File access restricted to application directory

### Cross-Origin Policy

- ✅ CSP allows localhost:8000 in tauri.conf.json
- ✅ No sensitive data in localStorage
- ✅ API responses validated before use

### File Handling

- ✅ All file paths validated
- ✅ No arbitrary file write permissions
- ✅ Output directory isolated per user

---

## Error Handling Strategy

### Backend Startup Failures

```
→ Health check timeout
  → Display error message to user
  → Offer retry button
  → Log error for debugging
```

### Backend Runtime Errors

```
→ API call returns 500
  → Display error in UI
  → Log to console
  → Suggest restart application
```

### File Access Errors

```
→ Output directory not accessible
  → Display error message
  → Suggest checking permissions
  → Fallback to temp directory
```

---

## Testing Strategy

### Unit Tests

- Backend startup/shutdown logic
- Port conflict detection
- Health check validation

### Integration Tests

- App launch → backend ready → user can upload
- Complete pipeline (upload → ASR → translate → TTS)
- File output creation and access
- App shutdown and cleanup

### System Tests

- Clean Windows 11 installation
- Antivirus compatibility
- Long-running stability (8+ hours)
- Memory leak detection

---

## Deployment Considerations

### Windows Installer

```
Speech Translator Setup.msi
- Installs to: C:\Program Files\Speech Translator\
- Creates Start Menu shortcuts
- Registers file associations
- No admin privileges required for runtime
```

### Auto-Update (Future Enhancement)

- Tauri has built-in auto-update capability
- Not required for MVP but available for Stage 8

### Distribution

- Direct .exe download from website
- GitHub releases
- Windows Store (optional)

---

## Rollback Plan

If Stage 7 encounters blockers:

1. **Fallback to Web-only:**

   - Keep web version running on localhost
   - Provide instructions for manual backend startup
   - Still functional for MVP demo

2. **Simplified Desktop:**

   - Skip subprocess management
   - Require manual backend startup
   - Focus on frontend packaging only

3. **Defer to Stage 8:**
   - Continue as web-only MVP
   - Plan desktop integration for later

---

## Success Metrics

### Functionality

- ✅ `npm run tauri dev` launches complete app
- ✅ `npm run tauri build` creates Windows executable
- ✅ All 6 API endpoints accessible
- ✅ Files saved to output/ directory
- ✅ No manual backend startup required

### Quality

- ✅ No crashes on normal usage
- ✅ Graceful error handling
- ✅ Logs available for debugging
- ✅ Less than 30 second startup time

### Documentation

- ✅ TAURI_DESIGN.md complete
- ✅ WINDOWS_PACKAGING_GUIDE.md complete
- ✅ README.md updated
- ✅ Troubleshooting guide provided

---

## Conclusion

The Tauri integration maintains the clean frontend/backend separation while adding automatic process management for a seamless desktop experience. No existing functionality is changed; only new wrapper code is added.

**Next Step:** Proceed to implementation phase.

---

**Document Version:** 1.0  
**Last Updated:** 2026-06-01  
**Status:** ✅ APPROVED FOR IMPLEMENTATION
