@echo off
REM Backend Executable Build and Test Script
REM This script builds backend.exe and runs verification tests

echo ======================================
echo Speech Translator Backend Build Script
echo ======================================
echo.

setlocal enabledelayedexpansion

REM Check if backend_build.spec exists
if not exist backend_build.spec (
    echo ERROR: backend_build.spec not found
    exit /b 1
)

echo [1/5] Cleaning previous build...
if exist build (
    rmdir /S /Q build 2>nul
)
echo Done.

echo.
echo [2/5] Running PyInstaller...
pyinstaller backend_build.spec --distpath ./build/dist --workpath ./build/work --specpath ./build
if !errorlevel! neq 0 (
    echo ERROR: PyInstaller build failed
    exit /b 1
)
echo Done.

echo.
echo [3/5] Verifying backend.exe exists...
if not exist build\dist\backend.exe (
    echo ERROR: backend.exe not found
    exit /b 1
)
echo Found: build\dist\backend.exe
echo Size:
for /f %%A in ('dir /b build\dist\backend.exe') do (
    dir build\dist\%%A | findstr /R "[0-9]"
)

echo.
echo [4/5] Starting backend.exe...
start "Speech Translator Backend" cmd /c "cd build\dist && backend.exe"
echo Backend started. Waiting 30 seconds for initialization...
timeout /t 30 /nobreak

echo.
echo [5/5] Running verification tests...
echo.

set PASSED=0
set FAILED=0

REM Test 1: Health check
echo Test 1: GET /health
curl -s http://localhost:8000/health >nul
if !errorlevel! equ 0 (
    echo   ✓ PASSED
    set /a PASSED+=1
) else (
    echo   ✗ FAILED
    set /a FAILED+=1
)

REM Test 2: API test endpoint
echo Test 2: GET /api/v1/test
curl -s http://localhost:8000/api/v1/test >nul
if !errorlevel! equ 0 (
    echo   ✓ PASSED
    set /a PASSED+=1
) else (
    echo   ✗ FAILED
    set /a FAILED+=1
)

echo.
echo ======================================
echo Build Summary
echo ======================================
echo Tests Passed: !PASSED!/2
echo Tests Failed: !FAILED!/2
if !FAILED! equ 0 (
    echo Status: ✓ SUCCESS
) else (
    echo Status: ✗ NEEDS ATTENTION
)

echo.
echo Next: Manual testing of upload, ASR, translation, and TTS endpoints
echo Backend is running at http://localhost:8000
