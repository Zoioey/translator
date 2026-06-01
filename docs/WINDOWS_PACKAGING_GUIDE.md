# Windows Packaging Guide - Speech Translator Desktop App

**Version:** 1.0  
**Date:** 2026-06-01  
**Target:** Windows 11 (Windows 10+ compatible)  
**Format:** Single .exe installer + executable

---

## Quick Start (TL;DR)

```bash
# Prerequisites: Node.js 18+, Python 3.11+, Rust (installed by Tauri)

# 1. Install dependencies
npm install

# 2. Development mode (test everything works)
npm run tauri dev

# 3. Build Windows executable
npm run tauri build

# 4. Find installer at: src-tauri/target/release/bundle/msi/
# 5. Run installer: Speech Translator Setup.msi
```

---

## Prerequisites

### System Requirements

- **OS:** Windows 10 22H2 or Windows 11
- **RAM:** 4GB minimum (8GB recommended)
- **Disk:** 500MB free
- **Network:** Internet connection (for TTS feature)

### Development Prerequisites (For Building)

#### Option A: Quick Setup with Installers

1. **Node.js 18.x or newer**

   - Download: https://nodejs.org/
   - Verify: `node --version`

2. **Python 3.11.x**

   - Download: https://www.python.org/
   - Verify: `python --version`
   - Add to PATH during installation

3. **Tauri CLI**

   ```bash
   npm install -g @tauri-apps/cli
   ```

4. **Rust Toolchain** (Tauri will help install)
   - Download: https://rustup.rs/
   - Run installer and follow prompts
   - Verify: `rustc --version`

#### Option B: Using Windows Package Manager

```powershell
# PowerShell (as Administrator)
winget install Node.js
winget install Python
winget install Rustup
```

---

## Step-by-Step Build Instructions

### Step 1: Prepare Project

```bash
# Clone/navigate to project
cd c:\Users\YourUsername\Desktop\translator

# Verify directory structure
dir /B
# Should show: frontend, backend, src-tauri, TAURI_DESIGN.md, etc.

# Install Node dependencies
cd frontend
npm install
npm install -D @tauri-apps/cli @tauri-apps/api
```

### Step 2: Configure Backend

```bash
# Navigate to backend
cd ..\backend

# Install Python dependencies
pip install -r requirements.txt

# Verify FastAPI starts
python main.py
# Should see: "Application startup complete"
# Press Ctrl+C to stop
```

### Step 3: Test Development Build

```bash
# From frontend directory
cd ..\frontend

# Start development application
npm run tauri dev

# Should open window with:
# - Title: "Speech Translator"
# - Size: 1200x800
# - Shows home page with "Start Translation" button
# - Backend starts automatically
# - All features functional

# Test complete pipeline:
# 1. Click "Start Translation"
# 2. Select audio file (or use default test)
# 3. Click Upload
# 4. Verify: ASR → Translation → TTS works

# When satisfied, close window
```

### Step 4: Create Production Build

```bash
# From frontend directory
# Clean previous builds (optional but recommended)
rmdir /S /Q .next
rmdir /S /Q src-tauri\target\release

# Build for production
npm run tauri build

# This process takes 5-15 minutes depending on:
# - Internet speed (downloading dependencies)
# - CPU speed (Rust compilation)
# - Disk speed (writing output files)

# Output directory created: src-tauri\target\release\bundle\msi\
```

### Step 5: Locate Installer

```bash
# After build completes, installer location:
cd src-tauri\target\release\bundle\msi\

# List files
dir /B

# Should show:
# - Speech Translator_[version]_x64_en-US.msi
# - version.json (metadata)
```

### Step 6: Install on Target System

#### Option A: Same Computer

```bash
# Double-click the .msi file
Start-Process "Speech Translator_1.0.0_x64_en-US.msi"

# Or right-click and "Install"
```

#### Option B: Different Computer

1. Copy `.msi` file to target computer
2. Double-click to install
3. Follow installation wizard
4. Choose installation directory (default: `C:\Program Files\Speech Translator\`)

### Step 7: Verify Installation

```bash
# After installation completes:

# Find application in Start Menu
# - Search: "Speech Translator"
# - Click to launch

# Or navigate to installed directory:
# C:\Program Files\Speech Translator\

# Verify application features:
# ✅ Window opens correctly
# ✅ Backend starts automatically (check taskbar)
# ✅ All buttons functional
# ✅ Upload works
# ✅ ASR/Translation/TTS complete
# ✅ Output files created in: C:\Users\[User]\AppData\Local\speech-translator\output\
```

---

## Configuration

### Tauri Configuration (src-tauri/tauri.conf.json)

```json
{
  "productName": "Speech Translator",
  "version": "1.0.0",
  "identifier": "com.speech-translator.app",

  "build": {
    "beforeDevCommand": "npm run dev",
    "devPath": "http://localhost:3000",
    "beforeBuildCommand": "npm run build",
    "frontendDist": "../.next"
  },

  "app": {
    "windows": [
      {
        "title": "Speech Translator",
        "width": 1200,
        "height": 800,
        "minWidth": 800,
        "minHeight": 600,
        "resizable": true,
        "fullscreen": false
      }
    ],
    "security": {
      "csp": "default-src 'self'; script-src 'self' 'unsafe-inline' 'unsafe-eval' http://localhost:8000; http://localhost:8001;"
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
        "all": true
      }
    }
  }
}
```

### Backend Configuration (backend/main.py)

No changes needed. FastAPI automatically:

- Listens on port 8000 (or specified PORT env var)
- Accepts connections from localhost
- Handles subprocess environment variables

---

## Troubleshooting

### Build Issues

#### Error: "Rust not found"

```bash
# Solution: Install Rust
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh

# Or download from: https://rustup.rs/
# Then restart terminal
```

#### Error: "Node modules not found"

```bash
# Solution: Reinstall dependencies
cd frontend
rm -r node_modules
npm install
npm install -D @tauri-apps/cli @tauri-apps/api
```

#### Error: "Python interpreter not found"

```bash
# Solution: Add Python to PATH
# Or specify explicitly in environment:
set PYTHON=C:\Python311\python.exe
npm run tauri build
```

#### Build takes too long or freezes

```bash
# This is normal (5-15 minutes first time)
# Check Activity Monitor to verify process is running
# If stuck >30 minutes, cancel (Ctrl+C) and retry

# Can speed up by:
# 1. Closing other applications
# 2. Ensuring good internet connection
# 3. Using faster disk (SSD vs HDD)
```

### Runtime Issues

#### Error: "Failed to start backend"

```
Diagnosis:
1. Check if Python 3.11+ installed: python --version
2. Check if FastAPI dependencies installed: pip list | grep fastapi
3. Try manual start: cd backend && python main.py

Solution:
- Reinstall backend requirements: pip install -r requirements.txt
- Check for port conflicts: netstat -ano | find "8000"
- Try different port: set PORT=8001 && app.exe
```

#### Error: "Backend health check timeout"

```
Diagnosis:
1. Check if backend subprocess started (check processes)
2. Check if FastAPI is responsive: curl http://localhost:8000/health

Solution:
- Increase timeout in src-tauri/src/main.rs (look for health_check_timeout)
- Ensure antivirus not blocking Python
- Check backend logs in: C:\Users\[User]\AppData\Local\speech-translator\logs\
```

#### Error: "Cannot access output directory"

```
Diagnosis:
- Check permissions on: C:\Users\[User]\AppData\Local\speech-translator\
- Check disk space

Solution:
- Run installer "As Administrator"
- Ensure user account has write permissions
- Free up disk space
```

#### Error: "Upload feature not working"

```
Diagnosis:
1. Check if backend responding: curl -X GET http://localhost:8000/health
2. Check if API endpoint exists: curl -X GET http://localhost:8000/docs

Solution:
- Restart application (backend will restart)
- Check firewall: Windows Defender → Allow App Through Firewall
- Look for error messages in browser console (Press F12)
```

---

## Advanced Configuration

### Custom Output Directory

Edit `backend/main.py`:

```python
OUTPUT_DIR = Path(os.getenv("SPEECH_TRANSLATOR_OUTPUT", "output/"))
```

Or set environment variable before running:

```powershell
$env:SPEECH_TRANSLATOR_OUTPUT = "C:\MyOutputFolder\"
Start-Process "Speech Translator.exe"
```

### Custom Backend Port

Edit `src-tauri/src/main.rs`:

```rust
const BACKEND_PORT: u16 = 8000; // Change this number
```

Rebuild application after change.

### Enable Backend Logging

Edit `backend/main.py`:

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

Logs will appear in: `C:\Users\[User]\AppData\Local\speech-translator\logs\`

---

## Performance Optimization

### First Launch Optimization

```
First launch (normal): 15-30 seconds
- ASR model loads (faster-whisper tiny: ~100MB)
- Python subprocess starts
- Next.js assets load

Subsequent launches: <5 seconds
- Model cached in memory
- Subprocess reuses port
- Assets cached in browser
```

### Memory Usage

```
Typical memory:
- Application window: 50-100MB
- FastAPI backend: 200-300MB (includes ASR model)
- Total: 250-400MB
```

### Startup Checklist

1. Ensure 500MB free disk space
2. Close unnecessary applications
3. Disable antivirus scanning temporarily (first run only)
4. Use wired connection if possible (faster backend start)

---

## Distribution

### Creating Installer for Others

```bash
# After successful build, installer file:
src-tauri\target\release\bundle\msi\Speech Translator_1.0.0_x64_en-US.msi

# Options for distribution:

# Option 1: Direct download
- Upload to website
- Users download and double-click to install

# Option 2: GitHub releases
- Upload to: https://github.com/yourname/translator/releases
- Users download and run installer

# Option 3: Windows Store
- Requires developer account
- More complex process (not covered here)
```

### Installer Customization

Edit `src-tauri/tauri.conf.json`:

```json
{
  "productName": "Speech Translator",
  "version": "1.0.0",
  "identifier": "com.speech-translator.app"
}
```

Customize:

- `productName` - appears in Start Menu and Programs list
- `version` - installer version numbering
- `identifier` - unique identifier for Windows registry

---

## Uninstallation

### For Users

1. Windows Settings → Apps → Installed apps
2. Search for "Speech Translator"
3. Click → Uninstall
4. Follow uninstall wizard
5. Confirm removal

### Manual Uninstall (If Needed)

```powershell
# PowerShell (as Administrator)
$app = Get-WmiObject -Query "SELECT * FROM Win32_Product WHERE Name = 'Speech Translator'"
$app.Uninstall()
```

### Clean Removal (Delete User Data)

```bash
# This removes saved files and settings
rmdir /S "C:\Users\[User]\AppData\Local\speech-translator"
```

---

## Validation Checklist

Before releasing to users, verify:

- [ ] Application launches without errors
- [ ] Home page displays correctly
- [ ] "Start Translation" button visible and clickable
- [ ] Upload page loads correctly
- [ ] Audio file selection works
- [ ] File upload completes successfully
- [ ] ASR transcription produces output
- [ ] Translation translates correctly
- [ ] TTS generates audio file
- [ ] Audio player displays and plays file
- [ ] Output files saved to correct directory
- [ ] Error messages are clear and helpful
- [ ] Application closes cleanly (backend terminates)
- [ ] No temporary files left after uninstall
- [ ] Works on clean Windows 11 installation
- [ ] Installer completes in <2 minutes

---

## Frequently Asked Questions

**Q: Can I run multiple instances?**  
A: No, only one instance per user. Subsequent launches will bring existing window to foreground.

**Q: What if I want to modify the frontend?**  
A: Edit files in `frontend/app/` and rebuild. Changes automatically included in next installer.

**Q: How do I update the application?**  
A: Increment version in `tauri.conf.json`, rebuild, and provide new installer. Users can run new installer over existing installation.

**Q: Can it work offline?**  
A: Almost. ASR and Translation work offline. TTS requires internet (but has pyttsx3 fallback for offline mode).

**Q: Why is backend bundled instead of in separate installer?**  
A: Simpler for end users (one-click installation), easier to update atomically, cleaner uninstall.

**Q: What about auto-updates?**  
A: Tauri supports auto-updates but disabled for MVP. Can be added in Stage 8.

**Q: How large is the installer?**  
A: Approximately 150-200MB (includes Python runtime, ASR model, all dependencies).

---

## Support & Issues

### Collecting Debug Information

If users report issues:

```bash
# Backend logs
cat %LOCALAPPDATA%\speech-translator\logs\backend.log

# Frontend console
Press F12 in application → Console tab

# System info
systeminfo > debug_info.txt

# Process info
Get-Process | Select-Object Name, Memory | Out-File debug_process.txt

# Send to developer for analysis
```

### Common Issues and Solutions

```
Issue: "Connection refused"
→ Backend not starting
→ Check port conflicts (netstat -ano | findstr 8000)
→ Ensure Python installed correctly

Issue: "Module not found"
→ Backend dependencies missing
→ Reinstall: pip install -r requirements.txt

Issue: "Audio not working"
→ Microphone/speakers not configured
→ Check Windows sound settings

Issue: "Slow performance"
→ ASR model loading first time
→ Close other applications
→ Wait 30+ seconds on first launch
```

---

## Next Steps (Stage 8+)

### Planned Enhancements

- [ ] Auto-update capability
- [ ] System tray icon
- [ ] Multiple language UI
- [ ] Custom output directory selection
- [ ] Real-time progress indicators
- [ ] Dark mode support
- [ ] macOS/Linux builds
- [ ] Signed installer for SmartScreen bypass

### Deployment Pipeline

- [ ] CI/CD automation (GitHub Actions)
- [ ] Automated testing on Windows builds
- [ ] Auto-signing of executables
- [ ] Release automation to website/GitHub

---

## Conclusion

This guide covers everything needed to build, test, and distribute the Speech Translator Windows desktop application. The automated process minimizes manual steps while maintaining flexibility for customization.

**For Questions or Issues:**

- Check troubleshooting section
- Review Tauri documentation: https://tauri.app/
- Check application logs in AppData/Local/speech-translator/

---

**Last Updated:** 2026-06-01  
**Version:** 1.0  
**Status:** ✅ READY FOR IMPLEMENTATION
