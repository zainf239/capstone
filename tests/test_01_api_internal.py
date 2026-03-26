"""Internal API tests using FastAPI TestClient.

These tests use TestClient to test the API without starting a server.
They verify that endpoints exist, return expected status codes, and
return expected data structures.
"""

import pytest


def test_root_endpoint(test_client):
    """Test the root endpoint returns welcome message."""
    response = test_client.get("/")
    assert response.status_code == 200

    data = response.json()
    assert "message" in data
    assert "version" in data
    assert data["docs"] == "/docs"
    assert data["health"] == "/health"


def test_health_endpoint(test_client):
    """Test the health check endpoint."""
    response = test_client.get("/health")
    assert response.status_code == 200

    data = response.json()
    assert data["status"] == "healthy"
    assert "timestamp" in data
    assert data["service"] == "wikipedia-rag"
    assert "version" in data


def test_info_endpoint(test_client):
    """Test the system info endpoint."""
    response = test_client.get("/info")
    assert response.status_code == 200

    data = response.json()
    assert "service" in data
    assert "version" in data
    assert "description" in data
    assert "endpoints" in data
    assert data["status"] == "operational"


def test_openapi_docs_accessible(test_client):
    """Test that OpenAPI documentation is accessible."""
    # Test OpenAPI JSON
    response = test_client.get("/openapi.json")
    assert response.status_code == 200

    openapi_spec = response.json()
    assert "openapi" in openapi_spec
    assert "info" in openapi_spec
    assert "paths" in openapi_spec


def test_swagger_docs_accessible(test_client):
    """Test that Swagger UI docs are accessible."""
    response = test_client.get("/docs")
    assert response.status_code == 200


def test_nonexistent_endpoint_returns_404(test_client):
    """Test that requesting a non-existent endpoint returns 404."""
    response = test_client.get("/this-does-not-exist")
    assert response.status_code == 404
