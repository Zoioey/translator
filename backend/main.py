from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api import routes
import os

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

@app.get("/health")
async def health_check():
    return {"status": "healthy", "message": "Speech Translator API is running"}

# Include API routes
app.include_router(routes.router, prefix="/api/v1")

if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8000))
    uvicorn.run(app, host="127.0.0.1", port=port)