# -*- mode: python ; coding: utf-8 -*-
# PyInstaller spec file - SIMPLIFIED VERSION
# Faster build without bundling torch data files

block_cipher = None

hiddenimports = [
    'fastapi',
    'uvicorn',
    'uvicorn.protocols.http.auto',
    'uvicorn.lifespan.on',
    'starlette.middleware.cors',
    'pydantic',
    'pydantic.json',
    'python_multipart',
    'faster_whisper',
    'torch',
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
    ],
    hiddenimports=hiddenimports,
    hookspath=[],
    runtime_hooks=[],
    excludedimports=['matplotlib', 'PIL'],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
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
)
