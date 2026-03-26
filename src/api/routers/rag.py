"""API router for RAG (answer generation) endpoints."""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from ailab.rag import WikipediaRAG
from config import TOP_K_RETRIEVAL, TEMPERATURE, MAX_TOKENS

router = APIRouter(prefix="/generate", tags=["RAG"])

# Global RAG instance
_rag_instance: Optional[WikipediaRAG] = None


def get_rag() -> WikipediaRAG:
    """Get or create the RAG instance."""
    global _rag_instance
    if _rag_instance is None:
        _rag_instance = WikipediaRAG()
    return _rag_instance


class GenerateRequest(BaseModel):
    """Request model for generate endpoint."""
    query: str = Field(..., description="The question to answer")
    top_k: Optional[int] = Field(
        None,
        description=f"Number of context documents to retrieve (default: {TOP_K_RETRIEVAL})"
    )
    temperature: Optional[float] = Field(
        None,
        description=f"LLM temperature for generation (default: {TEMPERATURE})",
        ge=0.0,
        le=2.0
    )
    max_tokens: Optional[int] = Field(
        None,
        description=f"Maximum tokens in response (default: {MAX_TOKENS})",
        ge=1,
        le=4000
    )


class Source(BaseModel):
    """Model for a source document."""
    text: str
    score: Optional[float]
    metadata: Dict[str, Any]
    node_id: str


class GenerateResponse(BaseModel):
    """Response model for generate endpoint."""
    answer: str
    query: str
    num_sources: int
    sources: List[Source]
    metadata: Dict[str, Any]


class ReadyResponse(BaseModel):
    """Response model for ready check."""
    ready: bool
    retrieval_ready: bool
    llm_ready: bool
    message: str


@router.post("/", response_model=GenerateResponse)
async def generate_answer(request: GenerateRequest):
    """Generate an answer using Retrieval-Augmented Generation (RAG).

    This endpoint performs the complete RAG pipeline:
    1. Retrieves relevant context documents for the query
    2. Constructs an augmented prompt with the context
    3. Generates an answer using GPT-4o
    4. Returns the answer with source documents

    Args:
        request: GenerateRequest with query and optional parameters

    Returns:
        GenerateResponse with answer and sources
    """
    rag = get_rag()

    # Check if system is ready
    ready_status = rag.check_ready()
    if not ready_status["ready"]:
        raise HTTPException(
            status_code=503,
            detail="RAG system not ready. Ensure data has been ingested at POST /ingest/"
        )

    try:
        # Generate answer
        result = rag.generate_answer(
            query=request.query,
            top_k=request.top_k,
            temperature=request.temperature,
            max_tokens=request.max_tokens
        )

        return GenerateResponse(**result)

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Answer generation failed: {str(e)}"
        )


@router.get("/ready", response_model=ReadyResponse)
async def check_ready():
    """Check if the RAG system is ready to generate answers.

    Returns:
        ReadyResponse with system status
    """
    rag = get_rag()
    status = rag.check_ready()
    return ReadyResponse(**status)


@router.post("/batch")
async def generate_batch(queries: List[str]):
    """Generate answers for multiple queries in batch.

    Args:
        queries: List of question strings

    Returns:
        List of answers with metadata
    """
    rag = get_rag()

    # Check if system is ready
    ready_status = rag.check_ready()
    if not ready_status["ready"]:
        raise HTTPException(
            status_code=503,
            detail="RAG system not ready"
        )

    results = []
    for query in queries:
        try:
            result = rag.generate_answer(query=query)
            results.append(result)
        except Exception as e:
            results.append({
                "query": query,
                "error": str(e),
                "answer": None
            })

    return {
        "num_queries": len(queries),
        "results": results
    }
