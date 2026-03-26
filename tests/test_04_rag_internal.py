"""Internal tests for RAG (answer generation) functionality."""

import pytest


def test_rag_module_imports():
    """Test that RAG module can be imported."""
    from ailab.rag import WikipediaRAG
    assert WikipediaRAG is not None


def test_rag_instance_creation():
    """Test creating a RAG instance."""
    from ailab.rag import WikipediaRAG

    rag = WikipediaRAG()
    assert rag is not None
    assert rag.retrieval is not None
    assert rag.llm is not None
    assert rag.temperature is not None
    assert rag.max_tokens is not None


def test_generate_ready_endpoint(test_client):
    """Test the /generate/ready endpoint."""
    response = test_client.get("/generate/ready")
    assert response.status_code == 200

    data = response.json()
    assert "ready" in data
    assert "retrieval_ready" in data
    assert "llm_ready" in data
    assert "message" in data
    assert isinstance(data["ready"], bool)


def test_generate_endpoint_structure(test_client):
    """Test that the /generate POST endpoint exists and requires a query."""
    # Test without data - should fail validation
    response = test_client.post("/generate/", json={})
    assert response.status_code == 422  # Validation error

    # Test with query but possibly no index - should fail with 503 or work
    response = test_client.post("/generate/", json={"query": "test"})
    assert response.status_code in [200, 503]


def test_generate_request_validation(test_client):
    """Test generate request validation."""
    # Missing query field
    response = test_client.post("/generate/", json={})
    assert response.status_code == 422

    # Valid structure (may fail at runtime if no index)
    response = test_client.post("/generate/", json={"query": "test query"})
    assert response.status_code in [200, 503]

    # With all parameters
    response = test_client.post("/generate/", json={
        "query": "test",
        "top_k": 3,
        "temperature": 0.5,
        "max_tokens": 200
    })
    assert response.status_code in [200, 503]


def test_generate_request_parameter_validation(test_client):
    """Test parameter validation for generate endpoint."""
    # Invalid temperature (too high)
    response = test_client.post("/generate/", json={
        "query": "test",
        "temperature": 3.0
    })
    assert response.status_code == 422

    # Invalid temperature (negative)
    response = test_client.post("/generate/", json={
        "query": "test",
        "temperature": -1.0
    })
    assert response.status_code == 422

    # Invalid max_tokens (too low)
    response = test_client.post("/generate/", json={
        "query": "test",
        "max_tokens": 0
    })
    assert response.status_code == 422


def test_batch_endpoint_structure(test_client):
    """Test the /generate/batch endpoint structure."""
    # Test with empty list
    response = test_client.post("/generate/batch", json=[])
    assert response.status_code in [200, 503, 422]

    # Test with list of questions
    response = test_client.post("/generate/batch", json=["test1", "test2"])
    assert response.status_code in [200, 503]


def test_rag_check_ready():
    """Test the RAG check_ready method."""
    from ailab.rag import WikipediaRAG

    rag = WikipediaRAG()
    status = rag.check_ready()

    assert isinstance(status, dict)
    assert "ready" in status
    assert "retrieval_ready" in status
    assert "llm_ready" in status
    assert isinstance(status["ready"], bool)


def test_rag_prompt_construction():
    """Test that prompt construction works."""
    from ailab.rag import WikipediaRAG

    rag = WikipediaRAG()

    # Create sample documents
    docs = [
        {"text": "Sample document 1", "score": 0.9, "metadata": {}, "node_id": "1"},
        {"text": "Sample document 2", "score": 0.8, "metadata": {}, "node_id": "2"}
    ]

    prompt = rag._construct_prompt("What is AI?", docs)

    assert isinstance(prompt, str)
    assert "What is AI?" in prompt
    assert "Sample document 1" in prompt
    assert "Sample document 2" in prompt
    assert "Context" in prompt or "Document" in prompt


def test_llm_configured():
    """Test that LLM is properly configured."""
    from ailab.rag import WikipediaRAG

    rag = WikipediaRAG()
    llm = rag.llm

    assert llm is not None
    # Verify it's an Azure OpenAI chat model
    assert hasattr(llm, "model") or hasattr(llm, "model_name")
