"""Internal tests for data ingestion functionality."""

import pytest
from pathlib import Path
import shutil


def test_ingestion_module_imports():
    """Test that ingestion module can be imported."""
    from ailab.ingestion import WikipediaIngestion
    assert WikipediaIngestion is not None


def test_ingestion_instance_creation():
    """Test creating an ingestion instance."""
    from ailab.ingestion import WikipediaIngestion

    ingestion = WikipediaIngestion()
    assert ingestion is not None
    assert ingestion.embedding_model is not None
    assert ingestion.vector_store_path is not None


def test_ingest_exists_endpoint(test_client):
    """Test the /ingest/exists endpoint."""
    response = test_client.get("/ingest/exists")
    assert response.status_code == 200

    data = response.json()
    assert "exists" in data
    assert "path" in data
    assert isinstance(data["exists"], bool)


def test_ingest_status_endpoint(test_client):
    """Test the /ingest/status endpoint."""
    response = test_client.get("/ingest/status")
    assert response.status_code == 200

    data = response.json()
    assert "index_exists" in data
    assert "stats" in data
    assert isinstance(data["index_exists"], bool)
    assert isinstance(data["stats"], dict)


def test_ingest_endpoint_structure(test_client):
    """Test that the /ingest POST endpoint is accessible.

    Note: This test doesn't actually run ingestion (too slow for unit tests).
    It just verifies the endpoint exists and has proper structure.
    """
    # Just verify endpoint exists - actual ingestion tested in external tests
    from api.main import app
    routes = [route.path for route in app.routes]
    assert "/ingest/" in routes or any("/ingest" in route for route in routes)


def test_delete_endpoint_structure(test_client):
    """Test that the /ingest DELETE endpoint exists."""
    # Test delete on non-existent index
    response = test_client.delete("/ingest/")
    assert response.status_code == 200

    data = response.json()
    assert "status" in data
    assert data["status"] == "not_found"


def test_ingestion_stats_structure():
    """Test that ingestion stats have expected structure."""
    from ailab.ingestion import WikipediaIngestion

    ingestion = WikipediaIngestion()
    stats = ingestion.get_stats()

    assert isinstance(stats, dict)
    assert "loaded" in stats
    assert isinstance(stats["loaded"], bool)


def test_index_exists_check():
    """Test the index_exists method."""
    from ailab.ingestion import WikipediaIngestion

    ingestion = WikipediaIngestion()
    exists = ingestion.index_exists()

    assert isinstance(exists, bool)


def test_embedding_model_configured():
    """Test that embedding model is properly configured."""
    from ailab.ingestion import WikipediaIngestion

    ingestion = WikipediaIngestion()
    embed_model = ingestion.embedding_model

    assert embed_model is not None
    # Verify it's an Azure OpenAI embedding model
    assert hasattr(embed_model, "model_name") or hasattr(embed_model, "model")
