"""
AI DVR - Main FastAPI Application
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from contextlib import asynccontextmanager
from pathlib import Path
import uvicorn

from app.core.config import settings
from app.models.database import Base, engine
from app.api import cameras, recordings, events, faces, settings as settings_api, websocket
from app.services import video_service, ai_service


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events"""
    # Startup
    print("🚀 Starting AI DVR Server...")
    
    # Create storage directories
    storage_dirs = [
        settings.storage_path,
        settings.storage_path / "recordings",
        settings.storage_path / "thumbnails",
        settings.storage_path / "snapshots",
        settings.storage_path / "faces",
    ]
    for dir_path in storage_dirs:
        dir_path.mkdir(parents=True, exist_ok=True)
    
    # Create database tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    # Initialize services
    await video_service.initialize()
    await ai_service.initialize()
    
    print(f"✅ Server ready at http://{settings.host}:{settings.port}")
    
    yield
    
    # Shutdown
    print("👋 Shutting down AI DVR Server...")
    await video_service.shutdown()
    await ai_service.shutdown()


# Create FastAPI app
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="AI-Powered DVR with facial recognition and smart detection",
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(cameras.router, prefix="/api/cameras", tags=["Cameras"])
app.include_router(recordings.router, prefix="/api/recordings", tags=["Recordings"])
app.include_router(events.router, prefix="/api/events", tags=["Events"])
app.include_router(faces.router, prefix="/api/faces", tags=["Faces"])
app.include_router(settings_api.router, prefix="/api/settings", tags=["Settings"])
app.include_router(websocket.router, prefix="/api/ws", tags=["WebSocket"])

# Mount static files
storage_path = Path(settings.storage_path)
if storage_path.exists():
    app.mount("/storage", StaticFiles(directory=str(storage_path)), name="storage")


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "name": settings.app_name,
        "version": settings.app_version,
        "status": "running",
        "docs": "/docs",
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "version": settings.app_version,
    }


def run_server():
    """Run the server"""
    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
    )


if __name__ == "__main__":
    run_server()
