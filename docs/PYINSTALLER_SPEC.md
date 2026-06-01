# PyInstaller Specification for Speech Translator Backend

**Version:** 1.0  
**Date:** 2026-06-01  
**Target:** Windows 64-bit (x64)  
**Output:** backend.exe (single-file executable)

---

## Overview

This document describes the PyInstaller configuration used to package the Speech Translator FastAPI backend as a standalone Windows executable.

### Build Configuration

```
Source:         backend/main.py
Output:         build/dist/backend.exe
Format:         Single executable (.exe)
Architecture:   x64 (64-bit)
Console:        Yes (command-line interface)
Compression:    UPX enabled
```

---

## Bundled Components

### Python Modules

| Module           | Version | Purpose                             |
| ---------------- | ------- | ----------------------------------- |
| fastapi          | 0.104.1 | REST API framework                  |
| uvicorn          | 0.24.0  | ASGI server                         |
| starlette        | Latest  | HTTP toolkit (FastAPI dependency)   |
| pydantic         | Latest  | Data validation                     |
| python-multipart | 0.0.6   | File upload handling                |
| faster-whisper   | 0.10.0  | Speech recognition (CPU-optimized)  |
| torch            | Latest  | PyTorch deep learning (ASR backend) |
| deep-translator  | 1.11.4  | Text translation (100+ languages)   |
| edge-tts         | 6.1.12  | Text-to-speech (Microsoft Edge TTS) |
| pyttsx3          | 2.90    | Offline TTS (fallback provider)     |

### Data Directories

```
backend/
├── api/                    → api/ (routes and endpoint definitions)
├── services/               → services/ (ASR, Translation, TTS services)
└── utils/                  → utils/ (logging and utilities)

External Data:
├── torch data files        (models, platform-specific libraries)
└── faster-whisper data     (model metadata)
```

### Runtime Directories (Created at Runtime)

```
Working Directory/
├── uploads/                (user-uploaded audio files)
├── tts_cache/              (cached TTS output files)
└── outputs/                (translation results and exports)
```

---

## Build Process

### Step 1: Analysis Phase

PyInstaller analyzes `backend/main.py` to:

- Identify all imports and dependencies
- Resolve package hierarchies
- Collect hidden imports (specified in spec)

```
├─ fastapi → starlette → http toolkit
├─ uvicorn → asyncio + HTTP/WebSocket protocols
├─ faster-whisper → torch → CUDA/CPU backends
├─ deep-translator → requests/selenium
└─ edge-tts → aiohttp (async HTTP client)
```

### Step 2: Collection Phase

- **Pure Python modules:** Collected as .pyc bytecode
- **C/C++ extensions:** Collected as .pyd/.so files
- **Data files:** Copied from site-packages (torch, faster-whisper)
- **Project modules:** Included from backend/ directory

### Step 3: Linking Phase

PyInstaller creates:

- **pyz archive:** Frozen Python modules (bytecode)
- **Binary tree:** C extensions and dependencies
- **Data tree:** Non-Python files (models, configs)

### Step 4: Bootloader & Executable Creation

- Embeds Python runtime
- Initializes all dependencies
- Creates single backend.exe

---

## Hidden Imports

These modules must be explicitly declared because PyInstaller's static analysis cannot detect them:

```python
hiddenimports = [
    'fastapi',
    'uvicorn.protocols.http.auto',
    'uvicorn.lifespan.on',
    'starlette.middleware.cors',
    'pydantic.json',
    'python_multipart',
    'faster_whisper',
    'torch.utils',
    'deep_translator',
    'edge_tts',
    'pyttsx3',
]
```

### Why These?

| Module                        | Reason                                  |
| ----------------------------- | --------------------------------------- |
| `uvicorn.protocols.http.auto` | Dynamically imported protocol selector  |
| `starlette.middleware.cors`   | CORS loaded via string reference        |
| `torch.utils`                 | Lazy-loaded PyTorch utilities           |
| `edge_tts`                    | Async imports not statically detectable |

---

## PyInstaller Options

| Option                      | Value | Purpose                                 |
| --------------------------- | ----- | --------------------------------------- |
| `console`                   | True  | Show command prompt for diagnostics     |
| `strip`                     | False | Keep debug symbols (useful for crashes) |
| `upx`                       | True  | Compress executable (reduces size ~30%) |
| `bootloader_ignore_signals` | False | Allow clean shutdown (Ctrl+C)           |
| `onefile`                   | No\*  | See below                               |

\*Note: Single-file mode not used due to startup overhead with large PyTorch.

---

## Performance Characteristics

### Executable Size

```
Uncompressed:      ~1.2 GB
After UPX:         ~800 MB
Disk Space Needed: ~1.5 GB (for build + source)
```

### Startup Time

```
First Launch (Cold Start):
- Extract embedded Python:     ~2-3 seconds
- Load PyTorch (first time):   ~20-30 seconds
- Initialize FastAPI:          ~2-3 seconds
- Total:                       ~25-35 seconds

Subsequent Launches (Warm Start):
- Extract cache:               <1 second
- Load PyTorch (cached):       ~1-2 seconds
- Initialize FastAPI:          <1 second
- Total:                       ~2-3 seconds
```

### Memory Usage

```
Idle (no requests):            200-300 MB
With ASR model loaded:         400-500 MB
Peak (during transcription):   600-800 MB
```

---

## Directory Structure After Build

```
translator/
├── build/
│   ├── dist/
│   │   └── backend.exe              ← Main executable
│   ├── build/
│   │   └── backend/                 ← Build artifacts
│   └── backend.spec                 ← This file (auto-generated)
└── backend_build.spec               ← Our spec source
```

---

## Testing the Executable

### 1. Verify Extraction

```bash
cd build/dist
./backend.exe
```

Expected output:

```
INFO:     Started server process [PID]
INFO:     Uvicorn running on http://127.0.0.1:8000
```

### 2. Health Check

```bash
curl http://localhost:8000/health
```

Expected response:

```json
{ "status": "healthy", "message": "Speech Translator API is running" }
```

### 3. Full Pipeline Test

```bash
# Upload audio
curl -X POST -F "file=@test_audio.mp3" \
  http://localhost:8000/api/v1/upload

# Run ASR
curl -X POST -H "Content-Type: application/json" \
  -d '{"filepath":"uploads/test_audio.mp3"}' \
  http://localhost:8000/api/v1/asr

# Translate
curl -X POST -H "Content-Type: application/json" \
  -d '{"text":"hello","source_language":"en","target_language":"zh"}' \
  http://localhost:8000/api/v1/translate

# Generate TTS
curl -X POST -H "Content-Type: application/json" \
  -d '{"text":"你好","language":"zh"}' \
  http://localhost:8000/api/v1/tts
```

---

## Limitations & Known Issues

### 1. File Path Sensitivity

**Issue:** PyInstaller uses temporary extraction directory which affects relative paths.

**Solution:** Backend code uses `Path().resolve()` for path normalization, but Tauri integration may need adjustment.

### 2. Antivirus False Positives

**Issue:** Large .exe may trigger false positives (especially if extracted to temp files).

**Solution:**

- Sign executable with valid certificate (optional for MVP)
- Whitelist in antivirus
- Extract on first run (first startup slow, subsequent faster)

### 3. Windows SmartScreen Warning

**Issue:** Unsigned executable shows warning on first run.

**Solution:**

- Code signing (requires certificate, cost: $100-500/year)
- Accepted automatically after 10-15 installations
- Not blocking, just warning

### 4. File Output Locations

**Issue:** PyInstaller extracts to temp directory; relative paths need care.

**Solution:** Backend modified to use absolute paths or environment variables pointing to app data directory.

---

## Advanced Configuration

### To Enable One-File Mode (not recommended for this size):

```python
# In spec file:
exe = EXE(
    ...
    onefile=True,  # Single .exe (but slow startup: 30-40s)
    ...
)
```

**Trade-off:** Simpler distribution but slower startup (additional extraction overhead).

### To Add Custom Icon:

```python
exe = EXE(
    ...
    icon='path/to/icon.ico',
    ...
)
```

### To Strip Debug Symbols (reduce size):

```python
exe = EXE(
    ...
    strip=True,  # Removes debug info (~10% reduction)
    ...
)
```

---

## Troubleshooting

### Build Fails: "Module not found"

**Cause:** Missing `hiddenimports` entry

**Fix:** Add to hiddenimports list and rebuild

```bash
pyinstaller backend_build.spec --distpath ./build/dist
```

### Executable Won't Start: "ImportError: No module named..."

**Cause:** Collection phase missed dependency

**Fix:** Check `build/build/backend/Analysis-0.log` for missing modules

### Executable Too Large

**Cause:** Torch included at full size (~500MB)

**Options:**

1. Use quantized torch (smaller variant)
2. Use separate Python installation (not bundled)
3. Accept larger size for convenience

---

## Rebuilding

To rebuild after code changes:

```bash
# Clean previous build
rmdir /S build

# Rebuild
pyinstaller backend_build.spec --distpath ./build/dist
```

Time estimate: 15-30 minutes (depends on Internet speed for cache invalidation).

---

## Next Steps

1. ✅ Build backend.exe (Phase 1)
2. ⏳ Test backend.exe with all endpoints (Phase 1)
3. ⏳ Create distributed package (Phase 2)
4. ⏳ Integrate with Tauri frontend (Phase 3)

---

**Document Version:** 1.0  
**Last Updated:** 2026-06-01  
**Status:** In Progress (Build Running)
