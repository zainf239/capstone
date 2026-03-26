"""FastAPI application for the Wikipedia RAG system.

This module provides the main FastAPI application with health check and
observability endpoints. Additional functionality is added via routers.
"""

from fastapi import FastAPI
from fastapi.responses import JSONResponse
from datetime import datetime
import sys
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from config import API_TITLE, API_VERSION, API_DESCRIPTION
from api.routers import ingestion, retrieval, rag

# Create FastAPI app
app = FastAPI(
    title=API_TITLE,
    version=API_VERSION,
    description=API_DESCRIPTION
)

# Include routers
app.include_router(ingestion.router)
app.include_router(retrieval.router)
app.include_router(rag.router)


@app.get("/", tags=["Root"])
async def root():
    """Root endpoint with welcome message."""
    return {
        "message": "Wikipedia RAG System API",
        "version": API_VERSION,
        "docs": "/docs",
        "health": "/health"
    }


@app.get("/health", tags=["Health"])
async def health_check():
    """Health check endpoint.

    Returns system status and basic diagnostics.
    """
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "service": "wikipedia-rag",
        "version": API_VERSION
    }


@app.get("/info", tags=["Info"])
async def system_info():
    """Get system information and capabilities.

    Returns information about available endpoints and system state.
    """
    return {
        "service": API_TITLE,
        "version": API_VERSION,
        "description": API_DESCRIPTION,
        "endpoints": {
            "health": "/health",
            "docs": "/docs",
            "openapi": "/openapi.json"
        },
        "status": "operational"
    }


if __name__ == "__main__":
    import uvicorn
    from config import API_HOST, API_PORT

    uvicorn.run(
        "main:app",
        host=API_HOST,
        port=API_PORT,
        reload=True
    )
