# -*- mode: python ; coding: utf-8 -*-
# PyInstaller spec file for Speech Translator FastAPI backend
# Single-file executable with all dependencies

from PyInstaller.utils.hooks import collect_data_files, collect_submodules
import os

block_cipher = None

# Collect data files from torch and other packages
torch_data = collect_data_files('torch')
faster_whisper_data = collect_data_files('faster_whisper')

# Collect submodules
hiddenimports = [
    'fastapi',
    'uvicorn',
    'uvicorn.protocols',
    'uvicorn.protocols.http',
    'uvicorn.protocols.http.auto',
    'uvicorn.protocols.websocket',
    'uvicorn.protocols.websocket.auto',
    'uvicorn.lifespan',
    'uvicorn.lifespan.on',
    'uvicorn.server',
    'starlette',
    'starlette.middleware',
    'starlette.middleware.cors',
    'pydantic',
    'pydantic.json',
    'python_multipart',
    'faster_whisper',
    'torch',
    'torch.utils',
    'deep_translator',
    'edge_tts',
    'pyttsx3',
]

a = Analysis(
    ['backend/main.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('backend/api', 'api'),
        ('backend/services', 'services'),
        ('backend/utils', 'utils'),
    ] + torch_data + faster_whisper_data,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludedimports=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='backend',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=None,
)
