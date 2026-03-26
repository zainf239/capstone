"""API router for retrieval/query endpoints."""

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from ailab.retrieval import WikipediaRetrieval
from config import TOP_K_RETRIEVAL

router = APIRouter(prefix="/query", tags=["Query"])

# Global retrieval instance
_retrieval_instance: Optional[WikipediaRetrieval] = None


def get_retrieval() -> WikipediaRetrieval:
    """Get or create the retrieval instance."""
    global _retrieval_instance
    if _retrieval_instance is None:
        _retrieval_instance = WikipediaRetrieval()
    return _retrieval_instance


class QueryRequest(BaseModel):
    """Request model for query endpoint."""
    query: str = Field(..., description="The query text to search for")
    top_k: Optional[int] = Field(
        None,
        description=f"Number of results to return (default: {TOP_K_RETRIEVAL})"
    )


class DocumentResult(BaseModel):
    """Model for a single document result."""
    text: str
    score: Optional[float]
    metadata: Dict[str, Any]
    node_id: str


class QueryResponse(BaseModel):
    """Response model for query endpoint."""
    query: str
    num_results: int
    results: List[DocumentResult]


class StatsResponse(BaseModel):
    """Response model for retrieval stats."""
    loaded: bool
    num_nodes: Optional[int] = None
    embedding_model: Optional[str] = None
    vector_store_path: Optional[str] = None
    message: Optional[str] = None


@router.post("/", response_model=QueryResponse)
async def query_documents(request: QueryRequest):
    """Query the vector store for relevant documents.

    This endpoint:
    1. Generates an embedding for the query text
    2. Performs similarity search in the vector store
    3. Returns the top-K most relevant documents with scores

    Args:
        request: QueryRequest with query text and optional top_k

    Returns:
        QueryResponse with matching documents
    """
    retrieval = get_retrieval()

    # Check if index exists
    if not retrieval.index_exists():
        raise HTTPException(
            status_code=404,
            detail="No vector index found. Run ingestion first at POST /ingest/"
        )

    try:
        # Perform query
        results = retrieval.query(
            query_text=request.query,
            top_k=request.top_k
        )

        return QueryResponse(
            query=request.query,
            num_results=len(results),
            results=results
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Query failed: {str(e)}"
        )


@router.get("/stats", response_model=StatsResponse)
async def get_stats():
    """Get retrieval system statistics.

    Returns:
        StatsResponse with index information
    """
    retrieval = get_retrieval()

    # Try to load index if not loaded
    if retrieval.index is None and retrieval.index_exists():
        retrieval.load_index()

    stats = retrieval.get_index_stats()
    return StatsResponse(**stats)


@router.get("/document/{node_id}")
async def get_document(node_id: str):
    """Retrieve a specific document by its node ID.

    Args:
        node_id: The node ID to retrieve

    Returns:
        Document data
    """
    retrieval = get_retrieval()

    if not retrieval.index_exists():
        raise HTTPException(
            status_code=404,
            detail="No vector index found"
        )

    doc = retrieval.get_document_by_id(node_id)

    if doc is None:
        raise HTTPException(
            status_code=404,
            detail=f"Document with ID {node_id} not found"
        )

    return doc


@router.get("/ready")
async def check_ready():
    """Check if the retrieval system is ready to serve queries.

    Returns:
        Dictionary with ready status
    """
    retrieval = get_retrieval()

    index_exists = retrieval.index_exists()
    index_loaded = retrieval.index is not None

    return {
        "ready": index_exists,
        "index_exists": index_exists,
        "index_loaded": index_loaded,
        "message": "Ready to serve queries" if index_exists else "Run ingestion first"
    }
