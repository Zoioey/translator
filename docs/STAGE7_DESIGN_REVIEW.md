# Stage 7 - Tauri Desktop Integration

## 设计审查文档 (Design Review)

**Date:** 2026-06-01  
**Phase:** Design Review (No Code Yet)  
**Status:** Ready for Approval

---

## 1. 高层架构设计

### 1.1 Current Architecture (Web Mode)

```
┌─────────────────────────────────┐
│     Web Browser (Port 3000)     │
├─────────────────────────────────┤
│                                 │
│  ┌─────────────────────────┐    │
│  │  Next.js Frontend       │    │
│  │  - React Components     │    │
│  │  - Tailwind Styling     │    │
│  │  - Audio Player         │    │
│  └─────────────────────────┘    │
│           ↓ HTTP REST            │
│  ┌─────────────────────────┐    │
│  │  FastAPI Backend        │    │
│  │  (Port 8000/8001)       │    │
│  │  - ASR                  │    │
│  │  - Translation          │    │
│  │  - TTS                  │    │
│  └─────────────────────────┘    │
│           ↓ Files                │
│  ┌─────────────────────────┐    │
│  │  File System            │    │
│  │  - uploads/             │    │
│  │  - tts_cache/           │    │
│  │  - outputs/             │    │
│  └─────────────────────────┘    │
│                                 │
└─────────────────────────────────┘
```

**特点:**

- 前后端分离清晰
- 手动启动两个进程 (Next.js + FastAPI)
- 开发友好但用户不方便

---

### 1.2 Target Architecture (Tauri Desktop)

```
┌──────────────────────────────────────────────────┐
│   Tauri Desktop Application (Windows)            │
├──────────────────────────────────────────────────┤
│                                                  │
│  ┌────────────────────────────────────────────┐ │
│  │  Tauri Main Window (Chromium Webview)      │ │
│  │  ┌──────────────────────────────────────┐  │ │
│  │  │  Next.js Frontend (Static Build)     │  │ │
│  │  │  - HTML/CSS/JS Assets                │  │ │
│  │  │  - React Components (Hydrated)       │  │ │
│  │  │  - Audio Player (HTML5)              │  │ │
│  │  └──────────────────────────────────────┘  │ │
│  │         ↓ HTTP REST (localhost:8000)       │ │
│  │  ┌──────────────────────────────────────┐  │ │
│  │  │  FastAPI Backend (Subprocess)        │  │ │
│  │  │  - ASR (faster-whisper)              │  │ │
│  │  │  - Translation (deep-translator)     │  │ │
│  │  │  - TTS (edge-tts + pyttsx3)          │  │ │
│  │  └──────────────────────────────────────┘  │ │
│  └────────────────────────────────────────────┘ │
│                                                  │
│  ┌────────────────────────────────────────────┐ │
│  │  Tauri Rust Backend                        │ │
│  │  - Subprocess Lifecycle Management         │ │
│  │  - Port & Process Management               │ │
│  │  - Health Checks                           │ │
│  │  - Cleanup on Exit                         │ │
│  └────────────────────────────────────────────┘ │
│                                                  │
│  ┌────────────────────────────────────────────┐ │
│  │  File System (AppData)                     │ │
│  │  - AppData/Local/speech-translator/        │ │
│  │    ├─ uploads/                             │ │
│  │    ├─ tts_cache/                           │ │
│  │    ├─ outputs/                             │ │
│  │    └─ logs/                                │ │
│  └────────────────────────────────────────────┘ │
│                                                  │
└──────────────────────────────────────────────────┘
```

**特点:**

- 完全打包的独立应用
- 自动启动后端
- 用户只需运行 .exe
- 进程生命周期管理自动化

---

### 1.3 Component Interaction Diagram

```
User Action              Tauri Layer              Python Layer              Storage
─────────────────────────────────────────────────────────────────────────────────

App Launch
    ↓
Tauri Main
    ↓
[start_backend cmd]  → Spawn Python
                        (PORT=8000)
                            ↓
                      Python Initializes
                      - Load ASR Model
                      - Connect to TTS
                      - Mount StaticFiles
                            ↓
                      Ready → /health OK
    ↓
Frontend Loads
    ↓
User Uploads File        Frontend Send         FastAPI Process      Save to
    ↓                    POST /upload    →         ↓          →    uploads/
Show ASR Button                         Handle Upload
    ↓
User Triggers ASR        POST /asr       Transcribe Audio         Cache Model
    ↓                       ↓                   ↓
Show Translation         Call /translate  Translate Text           (Local)
    ↓
Show TTS                 POST /tts         Generate MP3      Save to
    ↓                       ↓                   ↓              tts_cache/
Play Audio         Serve from /tts_cache  Return URL
    ↓
User Closes App
    ↓
Tauri Cleanup       Kill Python Process
    ↓
Clean Exit
```

---

## 2. Startup & Shutdown Flow

### 2.1 Application Startup Sequence

```
DIAGRAM: Application Startup Flow

T=0ms
    ├─ User double-clicks "Speech Translator.exe"
    │
T=50ms
    ├─ Tauri Runtime Initializes
    │  └─ Load Tauri Core (Rust)
    │     └─ Initialize Window Manager
    │
T=100ms
    ├─ [Tauri] start_backend Command Invoked
    │  ├─ Check if Python Already Running
    │  │  └─ If Yes: Skip, continue to frontend
    │  │
    │  ├─ If No:
    │  │  ├─ Locate Python Executable
    │  │  │  └─ Either system PATH or embedded
    │  │  │
    │  │  ├─ Build Command Line
    │  │  │  └─ python backend/main.py
    │  │  │     PORT=8000
    │  │  │
    │  │  └─ Spawn Child Process
    │  │     ├─ Store PID for later cleanup
    │  │     └─ Capture stdout/stderr for logs
    │
T=150ms (First Launch: +20-30s for model load)
    ├─ Python Backend Startup
    │  ├─ Import FastAPI
    │  ├─ Create App Instance
    │  ├─ Load ASR Model (faster-whisper tiny)
    │  │  └─ First time: ~20-30s
    │  │  └─ Subsequent: <1s (cached)
    │  │
    │  ├─ Initialize Services
    │  │  ├─ ASRService initialized
    │  │  ├─ TranslationService initialized
    │  │  └─ TTSService initialized (pyttsx3 ready)
    │  │
    │  ├─ Mount StaticFiles
    │  │  ├─ /uploads
    │  │  ├─ /tts_cache
    │  │  └─ /outputs
    │  │
    │  └─ Start uvicorn Server
    │     ├─ Listen on 127.0.0.1:8000
    │     └─ Ready to accept requests
    │
T=200ms
    ├─ [Tauri] Health Check Loop
    │  ├─ Send GET /health request
    │  ├─ If Success → Proceed to frontend
    │  ├─ If Timeout → Retry (max 10 attempts)
    │  │  └─ Retry interval: 1 second
    │  │
    │  └─ If Failed After Max Retries
    │     └─ Return Error to Frontend
    │        └─ Display Error Dialog
    │
T=250ms (Cold Start: +30s total)
    ├─ Frontend Loads
    │  ├─ Next.js Static Assets Loaded
    │  ├─ React Hydration Complete
    │  ├─ Components Mount
    │  └─ Layout.js useEffect()
    │     └─ Verify Backend Status
    │        └─ Enable UI Controls
    │
T=260ms
    ├─ Application Ready
    │  ├─ Window Visible to User
    │  ├─ Upload Button Clickable
    │  ├─ All Features Available
    │  └─ Both Processes Running
    │
    └─ User Can Start Using App


TIMELINE:
├─ Cold Start (first launch, model loading):  ~30-35 seconds
├─ Warm Start (model cached):                 ~5-10 seconds
└─ Subsequent Launches (app cached):          ~2-3 seconds
```

### 2.2 Application Shutdown Sequence

```
DIAGRAM: Application Shutdown Flow

User Closes Window
    ↓
Tauri Window Close Event
    ↓
[Tauri] Cleanup Handler
    ├─ Stop All Active Requests
    │  └─ Wait for in-flight API calls (max 5s)
    │
    ├─ [Tauri] stop_backend Command
    │  │
    │  ├─ Check if Python Process Running
    │  │
    │  └─ Graceful Shutdown
    │     ├─ Send SIGTERM to Python Process
    │     ├─ Wait 2 seconds for graceful exit
    │     │
    │     └─ If Not Exited:
    │        └─ Force Kill (SIGKILL)
    │
    ├─ Cleanup Temp Files
    │  └─ Close any open file handles
    │
    ├─ Save Session Data (optional)
    │  └─ User preferences, last used language
    │
    └─ Application Exits


TOTAL SHUTDOWN TIME: <1 second
```

---

## 3. File Structure Changes

### 3.1 Current Structure

```
translator/
├── frontend/
│   ├── app/
│   │   ├── layout.js
│   │   ├── page.js
│   │   └── upload/
│   │       └── page.js
│   ├── components/
│   ├── public/
│   ├── package.json
│   ├── tailwind.config.js
│   └── postcss.config.js
│
├── backend/
│   ├── api/
│   │   ├── __init__.py
│   │   └── routes.py
│   ├── services/
│   │   ├── asr_service.py
│   │   ├── translation_service.py
│   │   └── tts_service.py
│   ├── uploads/
│   ├── tts_cache/
│   ├── outputs/
│   ├── main.py
│   └── requirements.txt
│
├── README.md
├── DEVLOG.md
└── PROJECT_STATE.md
```

### 3.2 New Structure (With Tauri)

```
translator/
│
├── src-tauri/                         ← NEW: Tauri backend
│   ├── src/
│   │   ├── main.rs                    ← Tauri commands (backend mgmt)
│   │   ├── lib.rs                     ← Library exports
│   │   └── utils.rs                   ← Helper functions (path, logging)
│   │
│   ├── Cargo.toml                     ← Rust dependencies
│   ├── tauri.conf.json                ← Tauri configuration
│   │
│   └── target/
│       └── release/
│           ├── bundle/
│           │   └── msi/
│           │       └── Speech Translator_*.msi
│           └── src-tauri.exe
│
├── frontend/
│   ├── src/                           ← NEW: Source directory
│   │   └── utils/
│   │       └── backend.js             ← NEW: Backend manager service
│   │
│   ├── app/
│   │   ├── layout.js                  ← MODIFIED: Add backend init
│   │   ├── page.js
│   │   └── upload/
│   │       └── page.js
│   │
│   ├── components/
│   ├── public/
│   ├── .next/                         ← Build output
│   ├── package.json                   ← MODIFIED: Add Tauri deps
│   ├── next.config.js                 ← NEW: Next.js config
│   ├── tailwind.config.js
│   └── postcss.config.js
│
├── backend/
│   ├── api/
│   │   ├── __init__.py
│   │   └── routes.py                  ← MODIFIED: Path handling
│   ├── services/
│   │   ├── asr_service.py
│   │   ├── translation_service.py
│   │   └── tts_service.py
│   ├── main.py                        ← MODIFIED: Better logging
│   └── requirements.txt
│
├── .env.production                    ← NEW: Production env
├── .env.development                   ← NEW: Dev env
│
├── output/                            ← NEW: User output directory
│   └── .gitkeep
│
├── TAURI_DESIGN.md
├── TAURI_PRECHECK.md
├── WINDOWS_PACKAGING_GUIDE.md
├── PROJECT_STATE.md
└── README.md
```

### 3.3 Key Path Changes

| Type      | Current             | Tauri Dev      | Tauri Prod                  |
| --------- | ------------------- | -------------- | --------------------------- |
| Frontend  | localhost:3000      | localhost:3000 | Static (embedded)           |
| Backend   | localhost:8000/8001 | localhost:8000 | localhost:8000 (subprocess) |
| Uploads   | ./uploads/          | ./uploads/     | AppData/uploads/            |
| TTS Cache | ./tts_cache/        | ./tts_cache/   | AppData/tts_cache/          |
| Outputs   | ./outputs/          | ./outputs/     | AppData/outputs/            |
| Logs      | Console             | Console        | AppData/logs/               |

---

## 4. Files to Create (New)

### 4.1 Tauri Backend Files

#### `src-tauri/Cargo.toml`

**Purpose:** Rust project metadata and dependencies
**Size:** ~200 lines
**Key Dependencies:**

```toml
[dependencies]
tauri = "2.0"
serde = { version = "1", features = ["derive"] }
tokio = { version = "1", features = ["full"] }
```

#### `src-tauri/tauri.conf.json`

**Purpose:** Tauri application configuration
**Size:** ~150 lines
**Key Sections:**

- App metadata (name, version, identifier)
- Build settings
- Window configuration (size, min size, icon)
- Security allowlist (fs, http, process permissions)
- Tray icon settings (optional)

#### `src-tauri/src/main.rs`

**Purpose:** Tauri application entry point and commands
**Size:** ~300 lines
**Responsibilities:**

- `start_backend()` command - spawn Python subprocess
- `stop_backend()` command - gracefully kill Python
- `get_backend_status()` command - check /health
- `get_output_directory()` command - return AppData path
- Main window lifecycle management
- Error handling and logging

**Pseudocode:**

```rust
#[tauri::command]
async fn start_backend() -> Result<BackendStatus, String> {
    // 1. Check if already running (PS aux, ps list)
    // 2. Find Python executable
    // 3. Spawn subprocess with PORT=8000
    // 4. Store PID for cleanup
    // 5. Retry health checks (10x, 1s interval)
    // 6. Return status
}

#[tauri::command]
async fn stop_backend() -> Result<(), String> {
    // 1. Graceful SIGTERM
    // 2. Wait 2 seconds
    // 3. Force kill if needed
    // 4. Clear stored PID
}

fn main() {
    tauri::Builder::default()
        .invoke_handler(tauri::generate_handler![
            start_backend,
            stop_backend,
            get_backend_status,
            get_output_directory,
        ])
        .run(tauri::generate_context!())
}
```

---

### 4.2 Frontend Files

#### `frontend/src/utils/backend.js`

**Purpose:** Backend lifecycle management from frontend
**Size:** ~150 lines
**Exports:**

```javascript
export const backendManager = {
  async startBackend() {
    // Invoke Tauri start_backend command
  },

  async stopBackend() {
    // Invoke Tauri stop_backend command
  },

  async getStatus() {
    // Invoke Tauri get_backend_status command
  },

  async getOutputDirectory() {
    // Invoke Tauri get_output_directory command
  },
};
```

#### `frontend/next.config.js`

**Purpose:** Next.js build configuration
**Size:** ~50 lines
**Key Settings:**

```javascript
/** @type {import('next').NextConfig} */
const nextConfig = {
  // Static export for Tauri webview
  output: "export",

  // Disable Next.js image optimization
  images: {
    unoptimized: true,
  },

  // Inline CSS to reduce requests
  swcMinify: true,

  // Environment variables
  env: {
    NEXT_PUBLIC_API_BASE_URL: process.env.NEXT_PUBLIC_API_BASE_URL,
  },
};

module.exports = nextConfig;
```

#### `.env.production`

**Purpose:** Production environment variables
**Content:**

```
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
NODE_ENV=production
```

#### `.env.development`

**Purpose:** Development environment variables
**Content:**

```
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
NODE_ENV=development
```

---

### 4.3 Documentation Files

#### `TAURI_ARCHITECTURE.md`

**Purpose:** Detailed Tauri architecture documentation
**Size:** ~500 lines
**Topics:**

- Component communication
- Process lifecycle
- Error handling strategy
- Security model

#### `TAURI_DEPLOYMENT.md`

**Purpose:** Deployment and distribution guide
**Size:** ~300 lines
**Topics:**

- Building executables
- Installer customization
- Distribution channels
- Auto-update setup

---

## 5. Files to Modify (Changes)

### 5.1 frontend/package.json

**Current:**

```json
{
  "dependencies": {
    "react": "^18",
    "react-dom": "^18",
    "next": "14.0.0"
  },
  "devDependencies": {
    "autoprefixer": "^10",
    "postcss": "^8",
    "tailwindcss": "^3",
    "eslint": "^8",
    "eslint-config-next": "14.0.0"
  },
  "scripts": {
    "dev": "next dev",
    "build": "next build",
    "start": "next start",
    "lint": "next lint"
  }
}
```

**Modified:**

```json
{
  "dependencies": {
    "react": "^18",
    "react-dom": "^18",
    "next": "14.0.0",
    "@tauri-apps/api": "^2.0"
  },
  "devDependencies": {
    "autoprefixer": "^10",
    "postcss": "^8",
    "tailwindcss": "^3",
    "eslint": "^8",
    "eslint-config-next": "14.0.0",
    "@tauri-apps/cli": "^2.0"
  },
  "scripts": {
    "dev": "next dev",
    "build": "next build",
    "start": "next start",
    "lint": "next lint",
    "tauri": "tauri",
    "tauri:dev": "tauri dev",
    "tauri:build": "tauri build"
  }
}
```

**Changes:**

- Add `@tauri-apps/api` dependency
- Add `@tauri-apps/cli` dev dependency
- Add `tauri` scripts

---

### 5.2 frontend/app/layout.js

**Purpose:** Add backend initialization on app load

**Current:**

```javascript
import "./globals.css";

export const metadata = {
  title: "Speech Translator",
  description: "End-to-end speech translation application",
};

export default function RootLayout({ children }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
```

**Modified:**

```javascript
"use client";

import "./globals.css";
import { useEffect, useState } from "react";

export default function RootLayout({ children }) {
  const [backendReady, setBackendReady] = useState(false);
  const [error, setError] = useState(null);

  useEffect(() => {
    const initBackend = async () => {
      try {
        // Only in Tauri mode
        if (typeof window.__TAURI__ !== "undefined") {
          const { backendManager } = await import("../src/utils/backend");
          const result = await backendManager.startBackend();

          // Wait for health check
          let ready = false;
          for (let i = 0; i < 10; i++) {
            const status = await backendManager.getStatus();
            if (status.running) {
              ready = true;
              break;
            }
            await new Promise((r) => setTimeout(r, 1000));
          }

          if (!ready) {
            setError("Backend failed to start");
          } else {
            setBackendReady(true);
          }
        } else {
          setBackendReady(true); // Web mode
        }
      } catch (err) {
        setError(`Backend error: ${err.message}`);
      }
    };

    initBackend();

    return () => {
      // Cleanup on unmount
      if (typeof window.__TAURI__ !== "undefined") {
        const { backendManager } = require("../src/utils/backend");
        backendManager.stopBackend().catch(() => {});
      }
    };
  }, []);

  if (error) {
    return (
      <html lang="en">
        <body>
          <div className="error-dialog">
            <p>Error: {error}</p>
          </div>
        </body>
      </html>
    );
  }

  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
```

**Changes:**

- Make layout a client component
- Add backend initialization
- Add error handling
- Add cleanup on unmount

---

### 5.3 backend/main.py

**Current:**

```python
if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8000))
    uvicorn.run(app, host="127.0.0.1", port=port)
```

**Modified:**

```python
if __name__ == "__main__":
    import uvicorn
    import logging

    # Setup logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )

    port = int(os.getenv("PORT", 8000))

    # Log startup
    logging.info(f"Starting FastAPI on port {port}")

    # Use better path handling
    os.chdir(os.path.dirname(os.path.abspath(__file__)))

    uvicorn.run(
        app,
        host="127.0.0.1",
        port=port,
        log_level="info"
    )
```

**Changes:**

- Add logging configuration
- Better working directory handling
- Clear startup messages for debugging

---

### 5.4 backend/api/routes.py

**Minor Modifications:**

```python
# For ASR endpoint - path handling
uploads_dir = Path("uploads").resolve()
# Change to support both relative and absolute paths
if os.getenv("TAURI_APP"):
    uploads_dir = Path(os.getenv("APP_DATA_DIR", ".")) / "uploads"

# For TTS endpoint - provider tracking already done
# No major changes needed
```

**Changes:**

- Better path resolution for Tauri environment
- Support for AppData directory structure

---

## 6. Python Runtime Packaging Strategy

### 6.1 Option 1: Embedded Python (Recommended) ⭐

**Approach:**

```
Tauri Package Structure:
├─ Speech Translator.exe (Tauri launcher)
├─ resources/
│  └─ python-3.11.8/         (Embedded Python ~150MB)
│     ├─ python.exe
│     ├─ Lib/
│     └─ DLLs/
│
└─ app/
   ├─ frontend assets
   └─ backend code
```

**Implementation Steps:**

1. Download Python embeddable zip (python.org)
2. Extract to `src-tauri/resources/python/`
3. Install dependencies into Python site-packages:
   ```bash
   src-tauri/resources/python/python.exe -m pip install \
     -r backend/requirements.txt \
     --target src-tauri/resources/python/Lib/site-packages
   ```
4. In Tauri Rust code, use absolute path to Python:
   ```rust
   let python_path = format!("{}/resources/python/python.exe", app_path);
   ```

**Pros:**

- ✅ No system dependencies
- ✅ Guaranteed version
- ✅ Works on any Windows version
- ✅ Simplest for end users

**Cons:**

- ❌ Large package size (~600MB)
- ❌ First launch slower (model loading)

**Package Size:**

- Python Runtime: ~150MB
- Dependencies (installed): ~150MB
- faster-whisper model (cached): ~100MB
- PyTorch + ONNX: ~200MB
- **Total: ~600MB uncompressed → ~200MB compressed**

---

### 6.2 Option 2: System Python with Version Check (Alternative)

**Approach:**

```rust
// In main.rs
fn find_python() -> Result<String> {
  // 1. Check PATH for python.exe
  // 2. Check common installation paths
  // 3. Verify version >= 3.10
  // 4. If not found, offer download link
}
```

**Pros:**

- ✅ Smaller executable
- ✅ Uses system Python if available

**Cons:**

- ❌ Requires user to install Python
- ❌ Version conflicts possible
- ❌ Not recommended for end users

---

### 6.3 Decision: Use Option 1 (Embedded Python)

**Rationale:**

- End users should not need to install Python separately
- Consistent environment across systems
- Easier support and debugging
- Single .exe installation covers everything

---

## 7. Windows Packaging Strategy

### 7.1 Build Process

```
DIAGRAM: Windows Build & Packaging Flow

npm run tauri build
    ↓
┌─────────────────────┐
│ Step 1: Build Frontend
├─────────────────────┤
│ npm run build
│   └─ Generate .next/
│       ├─ Static HTML
│       ├─ CSS bundles
│       └─ JS chunks
│
└─────────────────────┘
    ↓
┌─────────────────────┐
│ Step 2: Prepare Assets
├─────────────────────┤
│ Copy to src-tauri/
│   └─ Embedded in Tauri build
│
└─────────────────────┘
    ↓
┌─────────────────────┐
│ Step 3: Compile Rust
├─────────────────────┤
│ cargo build --release
│   ├─ Compile Tauri backend
│   ├─ Link dependencies
│   └─ Generate .exe
│
└─────────────────────┘
    ↓
┌─────────────────────┐
│ Step 4: Bundle Python
├─────────────────────┤
│ Package Embedded Python
│   ├─ Include runtime
│   ├─ Include site-packages
│   └─ Include backend code
│
└─────────────────────┘
    ↓
┌─────────────────────┐
│ Step 5: Create Installer
├─────────────────────┤
│ WiX/NSIS Template
│   ├─ Generate .msi
│   ├─ Configure registry
│   └─ Add Start Menu shortcuts
│
└─────────────────────┘
    ↓
┌─────────────────────┐
│ Step 6: Sign (Optional)
├─────────────────────┤
│ Code Sign .exe & .msi
│   └─ Certificate: (optional)
│
└─────────────────────┘
    ↓
Output Files
├─ Speech Translator.exe (standalone)
├─ Speech Translator_1.0.0_x64.msi (installer)
└─ version.json
```

### 7.2 Installer Configuration (NSIS)

**Default Settings (Generated by Tauri):**

```
Installation Directory:
  C:\Program Files\Speech Translator\

Start Menu Group:
  Program Files/Speech Translator/
  ├─ Speech Translator
  └─ Uninstall Speech Translator

Registry:
  HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\
    └─ Speech Translator_*

Files:
  ├─ app.exe (main launcher)
  ├─ resources/
  │  ├─ python/
  │  └─ app/
  └─ update-assets/

AppData (User Data):
  %LOCALAPPDATA%\speech-translator\
  ├─ uploads/
  ├─ tts_cache/
  ├─ outputs/
  └─ logs/
```

### 7.3 Installer Size Estimation

```
Component                    Size        Notes
────────────────────────────────────────────────
Tauri Runtime                ~20MB       WebView, launcher
Python Embedded              ~150MB      3.11.8
Dependencies                 ~150MB      fastapi, torch, etc
Next.js Assets               ~5MB        Static build
Backend Code                 <1MB        Python source
Installer Overhead           ~10MB       WiX/NSIS
────────────────────────────────────────────────
Compressed Installer (.msi)  ~200MB      50 Mbps download: ~40s
After Installation           ~400MB      On disk

Typical Windows 11:
  C:/ available: 100GB+ (usually)
  Installation takes: <1 minute
```

---

## 8. Risk Analysis & Mitigation

### 8.1 Identified Risks

#### Risk 1: Backend Startup Delays

**Risk:** First launch takes 25-30 seconds (ASR model loading)

**Severity:** 🟡 Medium (User Experience Impact)

**Mitigation:**

```
1. Show splash screen with progress
   "Loading ASR Model (20-30s on first launch)..."

2. Implement loading animation
   - Spinner rotation
   - Status messages: "Initializing...", "Loading model...", "Ready!"

3. Cache model after first run
   - Subsequent launches: <5 seconds
   - Desktop shortcut can include "warm-up" flag
```

**Acceptance Threshold:**

- First launch: ≤ 35 seconds
- Warm launch: ≤ 10 seconds
- UI responsive during wait: ✅ Required

---

#### Risk 2: Port Conflicts

**Risk:** FastAPI port 8000 already in use

**Severity:** 🟡 Medium (Recovery Possible)

**Mitigation:**

```
1. Implement port scanning
   - Check if 8000 available
   - If not, try 8001, 8002, ... 8010

2. Store allocated port
   - Save to %LOCALAPPDATA%/speech-translator/config.json

3. Update frontend dynamically
   - Read port from Tauri command
   - Use in NEXT_PUBLIC_API_BASE_URL
```

**Implementation:**

```rust
// In main.rs
fn find_available_port(start: u16, end: u16) -> Result<u16> {
    for port in start..=end {
        if is_port_available(port) {
            return Ok(port);
        }
    }
    Err("No available ports".into())
}
```

---

#### Risk 3: Python Runtime Not Found

**Risk:** Embedded Python extraction fails or corrupted

**Severity:** 🔴 Critical (App Won't Run)

**Mitigation:**

````
1. Verify Python on startup
   ```rust
   fn verify_python_runtime() -> Result<()> {
       let python_path = get_python_path();
       if !python_path.exists() {
           return Err("Python runtime not found".into());
       }
       // Try to run simple command
       Command::new(python_path)
           .arg("--version")
           .status()?;
       Ok(())
   }
````

2. Show error dialog with resolution
   "Python runtime corrupted. Please reinstall the application."
3. Provide uninstall + reinstall guidance

```

**Prevention:**
- Verify checksums during installation
- Include health check in pre-startup
- Log Python path for debugging

---

#### Risk 4: Antivirus Blocking Python Subprocess

**Risk:** Windows Defender or 3rd-party AV blocks Python.exe

**Severity:** 🟡 Medium (User Can Whitelist)

**Mitigation:**
```

1. Embed Python with clear branding
   └─ Show: "Speech Translator Python Backend"
2. Document whitelisting process
   └─ Provide: INSTALLATION_GUIDE.md with AV steps
3. Show helpful error message
   "Python subprocess blocked by antivirus.
   Please add to whitelist and try again."

```

---

#### Risk 5: File System Permissions

**Risk:** User lacks write permission to AppData directory

**Severity:** 🟡 Medium (Installer Can Fix)

**Mitigation:**
```

1. Run installer as admin if needed
   └─ User prompted during installation
2. Check permissions on first run

   ```rust
   fn check_appdata_writable() -> Result<()> {
       let app_dir = get_app_data_dir();
       let test_file = app_dir.join(".write_test");
       std::fs::write(&test_file, "test")?;
       std::fs::remove_file(test_file)?;
       Ok(())
   }
   ```

3. Suggest fixes if permission denied
   - "Run as Administrator"
   - "Contact system administrator"

```

---

#### Risk 6: Long-Running Sessions

**Risk:** Memory leaks after 8+ hours of continuous use

**Severity:** 🟡 Medium (Sessions Typically Shorter)

**Mitigation:**
```

1. Monitor memory usage

   - Set threshold at 800MB
   - Log warning if exceeded

2. Implement cleanup

   - Periodically clear cache
   - Close idle connections

3. Graceful degradation

   - If memory critical: show warning
   - Suggest app restart

4. Include in UI
   - Memory indicator (optional)
   - "Restart" button if needed

```

---

### 8.2 Risk Summary Table

| Risk | Severity | Likelihood | Mitigation | Testing |
|------|----------|-----------|-----------|---------|
| Backend Startup Delay | 🟡 Medium | High | Splash screen | First launch test |
| Port Conflicts | 🟡 Medium | Low | Port scanning | Multiple launches |
| Python Not Found | 🔴 Critical | Very Low | Health check | Corrupt install sim |
| AV Blocking | 🟡 Medium | Medium | Clear messaging | AV test (optional) |
| Permission Issues | 🟡 Medium | Low | Admin check | Restricted user test |
| Memory Leaks | 🟡 Medium | Low | Monitor + cleanup | 8h+ session test |

**Overall Risk Level:** 🟢 **Low-Medium** (95%+ success rate with mitigations)

---

## 9. Design Decisions & Trade-offs

### 9.1 Decision: Next.js Static Export vs. Server Mode

**Options:**
```

Option A: Static Export (Recommended)
├─ npm run build → .next/ (HTML/CSS/JS only)
├─ No Node.js server needed
├─ Faster page loads (no SSR delay)
├─ Smaller package
└─ Perfect for Tauri webview

Option B: Server Mode
├─ npm run start → Node.js server runs
├─ SSR on every request
├─ Larger package (Node.js runtime)
├─ Slower initial load
└─ Unnecessary for this use case

```

**Decision:** ✅ **Option A (Static Export)**

**Rationale:**
- Faster startup
- Smaller package size
- No extra process management
- Tauri webview works perfectly with static assets

---

### 9.2 Decision: Python Subprocess vs. Native Rust

**Options:**
```

Option A: Python Subprocess (Recommended)
├─ Keep FastAPI as is
├─ Minimal code changes
├─ Battle-tested libraries (fastapi, faster-whisper)
├─ Easier maintenance
└─ Tauri just manages process

Option B: Rewrite in Rust
├─ Single process
├─ No subprocess overhead
├─ Rust learning curve
├─ Rebuild entire backend
└─ Loss of proven libraries (no Rust equivalent of faster-whisper)

Option C: Hybrid (some Rust, some Python)
├─ Complex architecture
├─ Hard to maintain
├─ Not recommended

```

**Decision:** ✅ **Option A (Python Subprocess)**

**Rationale:**
- No rewriting needed
- Minimal risk
- Better time-to-market
- Easier to debug and maintain

---

### 9.3 Decision: AppData vs. Portable Mode

**Options:**
```

Option A: AppData Directory (Recommended)
├─ Files: C:\Users\User\AppData\Local\speech-translator\
├─ Persistent across updates
├─ Clean uninstall
├─ Standard Windows practice
└─ ~600MB per user

Option B: Portable/Relative Paths
├─ Files: .exe/uploads/, .exe/tts_cache/
├─ Works anywhere without install
├─ Hard to find output files
├─ Non-standard
└─ Not recommended for production

```

**Decision:** ✅ **Option A (AppData)**

**Rationale:**
- Windows standard convention
- Easier user support
- Clean uninstall behavior
- Professional appearance

---

## 10. Implementation Sequence

### Phase 1: Foundation (Week 1)
```

1. Setup Tauri project structure
   - Create src-tauri/ directory
   - Initialize Cargo.toml
2. Basic Rust backend

   - start_backend() command (minimal version)
   - stop_backend() command
   - get_backend_status() command

3. Frontend integration skeleton
   - Create backend.js utility
   - Add layout.js modifications (basic)
   - Add Tauri dependencies to package.json

```

---

### Phase 2: Integration (Week 2)
```

1. Full Rust backend implementation

   - Subprocess management
   - Health checks
   - Error handling
   - Logging

2. Frontend initialization

   - Complete layout.js integration
   - Error dialogs
   - Loading states

3. Configuration
   - tauri.conf.json setup
   - .env files
   - next.config.js

```

---

### Phase 3: Packaging (Week 3)
```

1. Embed Python

   - Download Python 3.11.8 embeddable
   - Install dependencies
   - Verify completeness

2. Build optimization

   - Frontend: Optimize assets
   - Rust: Release build
   - Test build size

3. MSI installer
   - Configure WiX template
   - Add Start Menu shortcuts
   - Test installer

```

---

### Phase 4: Testing & QA (Week 4)
```

1. Functional testing

   - Installation: Clean Windows 11
   - First launch: ASR model loading
   - Complete workflow: Upload → ASR → Trans → TTS
   - Uninstall: Clean removal

2. Performance testing

   - Startup time: <35s cold, <10s warm
   - Memory usage: <800MB typical
   - Disk usage: 400MB installed

3. Edge cases
   - Port conflicts
   - No network (TTS fallback)
   - Antivirus interference
   - Permission issues

```

---

## 11. Success Criteria (Design Approval Checklist)

### Design Approval Gate

```

MUST APPROVE BEFORE STARTING IMPLEMENTATION:

Architecture
☐ Tauri subprocess management approach approved
☐ File structure and paths finalized
☐ Python runtime embedding strategy confirmed
☐ Windows packaging approach signed off

Process Flow
☐ Startup sequence acceptable
☐ Backend health check mechanism approved
☐ Error handling strategy clear
☐ Shutdown/cleanup process documented

Risk Management
☐ All risks identified and mitigations approved
☐ Acceptable risk level confirmed
☐ Testing strategy covers major risks
☐ Support/troubleshooting guide feasible

Implementation Feasibility
☐ Team capable of Rust (or willing to learn)
☐ Build tools available (Node.js, Rust, Python)
☐ Estimated timeline achievable
☐ Expertise gaps addressed

Deliverables
☐ Documentation complete and accurate
☐ File lists comprehensive
☐ Modification scope clear and limited
☐ Success criteria measurable

```

---

## 12. Design Review Questions for Approval

**Please Review & Answer:**

1. **Architecture Validation**
   - Does the Tauri subprocess approach work for your use case?
   - Are you comfortable with embedded Python packaging?
   - Do you want to explore any alternative approaches?

2. **Timeline & Resources**
   - Can this be implemented in ~7-8 hours as estimated?
   - Do you have Rust experience, or is learning acceptable?
   - Should we start immediately or defer to later?

3. **Scope Confirmation**
   - Is the "no code changes yet" approach acceptable?
   - Are the identified "modified files" scope acceptable?
   - Any files you want to keep untouched?

4. **Packaging Preferences**
   - Embedded Python vs. System Python - agree on Option 1?
   - AppData storage preferred over portable mode?
   - Need for Windows Store or direct .msi download only?

5. **Risk Acceptance**
   - Are identified risks and mitigations acceptable?
   - Any additional risks you want documented?
   - Risk tolerance level: Aggressive, Moderate, or Conservative?

6. **Next Steps**
   - Approve design to proceed with implementation?
   - Any design revisions needed before approval?
   - Timeline: Start immediately after approval?

---

## 13. Document Sign-Off

**Design Review Status:** ⏳ **PENDING APPROVAL**

**To Proceed to Stage 7 Implementation:**

Require approval of:
1. ✓ Architecture design (above)
2. ✓ File structure changes
3. ✓ Risk analysis & mitigations
4. ✓ Timeline & feasibility

**Approval By:** [To be completed]

**Date:** [To be completed]

**Approved:** [ ] YES  [ ] NO  [ ] WITH MODIFICATIONS

**Comments:** [To be completed]

---

**This design document is complete and ready for review.
No implementation will proceed until formal approval is received.**

---

**Document Version:** 1.0 Design
**Last Updated:** 2026-06-01
**Status:** ⏳ Awaiting Design Review Approval
```
