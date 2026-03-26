"""Internal tests for retrieval functionality."""

import pytest


def test_retrieval_module_imports():
    """Test that retrieval module can be imported."""
    from ailab.retrieval import WikipediaRetrieval
    assert WikipediaRetrieval is not None


def test_retrieval_instance_creation():
    """Test creating a retrieval instance."""
    from ailab.retrieval import WikipediaRetrieval

    retrieval = WikipediaRetrieval()
    assert retrieval is not None
    assert retrieval.embedding_model is not None
    assert retrieval.vector_store_path is not None


def test_query_ready_endpoint(test_client):
    """Test the /query/ready endpoint."""
    response = test_client.get("/query/ready")
    assert response.status_code == 200

    data = response.json()
    assert "ready" in data
    assert "index_exists" in data
    assert "index_loaded" in data
    assert "message" in data
    assert isinstance(data["ready"], bool)


def test_query_stats_endpoint(test_client):
    """Test the /query/stats endpoint."""
    response = test_client.get("/query/stats")
    assert response.status_code == 200

    data = response.json()
    assert "loaded" in data
    assert isinstance(data["loaded"], bool)


def test_query_endpoint_structure(test_client):
    """Test that the /query POST endpoint exists and requires a query.

    Note: This doesn't test actual querying (requires ingested data).
    It just verifies the endpoint structure.
    """
    # Test without data - should fail validation
    response = test_client.post("/query/", json={})
    assert response.status_code == 422  # Validation error

    # Test with query but no index - should fail with 404
    response = test_client.post("/query/", json={"query": "test"})
    # Either works (404 if no index, or 200 if index exists)
    assert response.status_code in [200, 404]


def test_query_request_validation(test_client):
    """Test query request validation."""
    # Missing query field
    response = test_client.post("/query/", json={})
    assert response.status_code == 422

    # Valid structure (may fail at runtime if no index)
    response = test_client.post("/query/", json={"query": "test query"})
    assert response.status_code in [200, 404]

    # With top_k parameter
    response = test_client.post("/query/", json={"query": "test", "top_k": 3})
    assert response.status_code in [200, 404]


def test_get_document_endpoint_structure(test_client):
    """Test the /query/document/{node_id} endpoint structure."""
    # Test with a fake node ID - should return 404
    response = test_client.get("/query/document/fake_id")
    assert response.status_code == 404


def test_retrieval_index_exists_check():
    """Test the index_exists method."""
    from ailab.retrieval import WikipediaRetrieval

    retrieval = WikipediaRetrieval()
    exists = retrieval.index_exists()

    assert isinstance(exists, bool)


def test_retrieval_stats_structure():
    """Test that retrieval stats have expected structure."""
    from ailab.retrieval import WikipediaRetrieval

    retrieval = WikipediaRetrieval()
    stats = retrieval.get_index_stats()

    assert isinstance(stats, dict)
    assert "loaded" in stats
    assert isinstance(stats["loaded"], bool)


def test_embedding_model_configured_for_retrieval():
    """Test that embedding model is properly configured for retrieval."""
    from ailab.retrieval import WikipediaRetrieval

    retrieval = WikipediaRetrieval()
    embed_model = retrieval.embedding_model

    assert embed_model is not None
    assert hasattr(embed_model, "model_name") or hasattr(embed_model, "model")
