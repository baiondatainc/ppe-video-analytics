"""FastAPI application entry point."""

import logging
import os
from typing import Optional
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .api import health, streams
from .services.vertex_client import init_vertex_client
from .services.inference_service import init_inference_service

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="PPE Detection Platform",
    description="Real-time PPE detection using Vertex AI",
    version="0.1.0",
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify allowed origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def startup():
    """Initialize application on startup."""
    logger.info("Starting PPE Detection Platform")
    
    # Initialize Vertex AI client (in mock mode if project not configured)
    project_id = os.getenv("GCP_PROJECT_ID", "mock-project")
    try:
        endpoint_id = os.getenv("VERTEX_ENDPOINT_ID")
        init_vertex_client(
            project_id=project_id,
            location=os.getenv("GCP_REGION", "us-central1"),
            endpoint_id=endpoint_id,
        )
        if os.getenv("GCP_PROJECT_ID"):
            logger.info(f"Initialized Vertex AI client for project {project_id}")
        else:
            logger.info("Using mock inference mode (GCP_PROJECT_ID not set)")
    except Exception as e:
        logger.error(f"Failed to initialize Vertex AI client: {e}")
        raise
    
    # Initialize inference service
    init_inference_service(
        batch_size=int(os.getenv("BATCH_SIZE", "8")),
        confidence_threshold=float(os.getenv("CONFIDENCE_THRESHOLD", "0.5")),
    )
    logger.info("Inference service initialized")


@app.on_event("shutdown")
async def shutdown():
    """Cleanup on shutdown."""
    logger.info("Shutting down PPE Detection Platform")


# Include routers
app.include_router(health.router)
app.include_router(streams.router)


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "PPE Detection Platform API",
        "version": "0.1.0",
        "docs": "/docs",
    }


if __name__ == "__main__":
    import uvicorn
    
    port = int(os.getenv("PORT", "8000"))
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=port,
        reload=True,
    )
