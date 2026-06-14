"""
FastAPI Application
"""
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from app.api.routes import router
from app.models.database import db
from app.utils import logger
from app.config import settings
import uvicorn
import time


# Track server start time for uptime calculation
server_start_time = time.time()


def create_app() -> FastAPI:
    """Create and configure FastAPI application."""
    
    app = FastAPI(
        title="Syno AI",
        description="Synthetic Data Generation Chatbot Backend",
        version="0.1.0",
        docs_url="/docs",
        redoc_url="/redoc",
    )
    
    # CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # Exception handler
    @app.exception_handler(Exception)
    async def global_exception_handler(request: Request, exc: Exception):
        logger.error(f"Global exception: {exc}")
        return JSONResponse(
            status_code=500,
            content={"detail": str(exc), "type": type(exc).__name__},
        )
    
    # Startup event
    @app.on_event("startup")
    async def startup_event():
        logger.info("Syno AI starting up...")
        await db.create_tables()
        logger.info("Database tables created")
    
    # Shutdown event
    @app.on_event("shutdown")
    async def shutdown_event():
        logger.info("Syno AI shutting down...")
    
    # Include routes
    app.include_router(router, prefix="/api/v1")
    
    # Include fine-tuning routes
    from app.api.finetuning_routes import finetuning_router
    app.include_router(finetuning_router, prefix="/api/v1")
    
    # Health check
    @app.get("/health")
    async def health_check():
        uptime_seconds = time.time() - server_start_time
        return {
            "status": "healthy",
            "service": "syno-ai",
            "version": "0.1.0",
            "uptime_seconds": uptime_seconds
        }
    
    @app.get("/")
    async def root():
        return {
            "service": "Syno AI",
            "version": "0.1.0",
            "docs": "/docs",
            "health": "/health",
        }
    
    return app


app = create_app()


if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level=settings.LOG_LEVEL.lower(),
    )
