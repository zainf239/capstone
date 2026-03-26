"""API router for data ingestion endpoints."""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Dict, Any
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from ailab.ingestion import WikipediaIngestion

router = APIRouter(prefix="/ingest", tags=["Ingestion"])

# Global ingestion instance
_ingestion_instance: WikipediaIngestion = None


def get_ingestion() -> WikipediaIngestion:
    """Get or create the ingestion instance."""
    global _ingestion_instance
    if _ingestion_instance is None:
        _ingestion_instance = WikipediaIngestion()
    return _ingestion_instance


class IngestResponse(BaseModel):
    """Response model for ingestion endpoint."""
    status: str
    message: str
    stats: Dict[str, Any]


class StatusResponse(BaseModel):
    """Response model for status endpoint."""
    index_exists: bool
    stats: Dict[str, Any]


@router.post("/", response_model=IngestResponse)
async def ingest_data():
    """Trigger data ingestion from HuggingFace dataset.

    This endpoint:
    1. Loads Wikipedia passages from HuggingFace
    2. Generates embeddings using Azure OpenAI
    3. Stores in local vector database

    Returns:
        IngestResponse with ingestion statistics
    """
    ingestion = get_ingestion()

    # Check if index already exists
    if ingestion.index_exists():
        return IngestResponse(
            status="already_exists",
            message="Index already exists. Delete it first if you want to re-ingest.",
            stats=ingestion.get_stats()
        )

    # Run ingestion
    try:
        stats = ingestion.ingest()

        if stats.get("loaded", False):
            return IngestResponse(
                status="success",
                message="Data ingested successfully",
                stats=stats
            )
        else:
            raise HTTPException(
                status_code=500,
                detail=f"Ingestion failed: {stats.get('error', 'Unknown error')}"
            )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Ingestion failed: {str(e)}"
        )


@router.get("/status", response_model=StatusResponse)
async def get_status():
    """Get ingestion status and statistics.

    Returns:
        StatusResponse with index status and stats
    """
    ingestion = get_ingestion()

    # Try to load existing index
    if ingestion.index_exists() and not ingestion.stats.get("loaded", False):
        ingestion.load_existing_index()

    return StatusResponse(
        index_exists=ingestion.index_exists(),
        stats=ingestion.get_stats()
    )


@router.get("/exists")
async def check_exists():
    """Check if vector store index exists.

    Returns:
        Dictionary with exists flag
    """
    ingestion = get_ingestion()
    return {
        "exists": ingestion.index_exists(),
        "path": str(ingestion.vector_store_path)
    }


@router.delete("/")
async def delete_index():
    """Delete the existing vector store index.

    Returns:
        Dictionary with deletion status
    """
    import shutil

    ingestion = get_ingestion()

    if not ingestion.index_exists():
        return {
            "status": "not_found",
            "message": "No index to delete"
        }

    try:
        # Delete the vector store directory
        shutil.rmtree(ingestion.vector_store_path)

        # Recreate empty directory
        ingestion.vector_store_path.mkdir(parents=True, exist_ok=True)

        # Reset instance
        global _ingestion_instance
        _ingestion_instance = None

        return {
            "status": "deleted",
            "message": "Index deleted successfully"
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to delete index: {str(e)}"
        )
