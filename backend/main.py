import sys
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from api import routes
import os
from pathlib import Path

app = FastAPI(
    title="Speech Translator API",
    description="Backend API for speech translation application",
    version="0.1.0"
)

# Configure CORS for local development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, restrict this to your frontend domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def get_app_dir():
    if getattr(sys, "frozen", False):
        return Path(sys.executable).parent
    return Path(__file__).resolve().parent

APP_DIR = get_app_dir()

(APP_DIR / "uploads").mkdir(exist_ok=True)
(APP_DIR / "tts_cache").mkdir(exist_ok=True)
(APP_DIR / "outputs").mkdir(exist_ok=True)

# # Ensure all required directories exist
# Path("uploads").mkdir(exist_ok=True)
# Path("tts_cache").mkdir(exist_ok=True)
# Path("outputs").mkdir(exist_ok=True)

@app.get("/health")
async def health_check():
    return {"status": "healthy", "message": "Speech Translator API is running"}

# Include API routes
# Serve uploaded files
app.mount(
    "/uploads",
    StaticFiles(directory=str(APP_DIR / "uploads")),
    name="uploads"
)

# Serve TTS cache files
app.mount(
    "/tts_cache",
    StaticFiles(directory=str(APP_DIR / "tts_cache")),
    name="tts_cache"
)

# Serve unified delivery outputs
app.mount(
    "/outputs",
    StaticFiles(directory=str(APP_DIR / "outputs")),
    name="outputs"
)
# app.mount(
#     "/outputs",
#     StaticFiles(directory="outputs"),
#     name="outputs"
# )
app.include_router(routes.router, prefix="/api/v1")

if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8000))
    uvicorn.run(app, host="127.0.0.1", port=port)