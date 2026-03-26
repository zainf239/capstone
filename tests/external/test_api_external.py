"""External API tests using requests library.

These tests require the API server to be running on localhost:8000.
They test the API from an external client perspective, verifying that:
- Endpoints are accessible over HTTP
- Responses are properly formatted
- The server handles requests correctly

To run:
1. Terminal 1: python src/api/main.py
2. Terminal 2: pytest tests/external/test_api_external.py
"""

import requests
import pytest
import time


# Base URL for API - assumes server is running locally
API_BASE_URL = "http://localhost:8000"


def check_server_running():
    """Check if the API server is running."""
    try:
        response = requests.get(f"{API_BASE_URL}/health", timeout=2)
        return response.status_code == 200
    except requests.exceptions.RequestException:
        return False


@pytest.fixture(scope="module", autouse=True)
def verify_server():
    """Verify that the server is running before running tests."""
    if not check_server_running():
        pytest.skip(
            "API server is not running. Start it with: python src/api/main.py"
        )


def test_external_root_endpoint():
    """Test root endpoint via HTTP request."""
    response = requests.get(f"{API_BASE_URL}/")
    assert response.status_code == 200

    data = response.json()
    assert "message" in data
    assert "version" in data
    assert data["docs"] == "/docs"


def test_external_health_endpoint():
    """Test health check endpoint via HTTP request."""
    response = requests.get(f"{API_BASE_URL}/health")
    assert response.status_code == 200

    data = response.json()
    assert data["status"] == "healthy"
    assert "timestamp" in data
    assert data["service"] == "wikipedia-rag"


def test_external_info_endpoint():
    """Test info endpoint via HTTP request."""
    response = requests.get(f"{API_BASE_URL}/info")
    assert response.status_code == 200

    data = response.json()
    assert "service" in data
    assert "version" in data
    assert "endpoints" in data
    assert data["status"] == "operational"


def test_external_openapi_json():
    """Test that OpenAPI JSON specification is accessible."""
    response = requests.get(f"{API_BASE_URL}/openapi.json")
    assert response.status_code == 200

    spec = response.json()
    assert "openapi" in spec
    assert "paths" in spec
    assert "/" in spec["paths"]
    assert "/health" in spec["paths"]


def test_external_docs_page():
    """Test that Swagger UI documentation page is accessible."""
    response = requests.get(f"{API_BASE_URL}/docs")
    assert response.status_code == 200
    assert "text/html" in response.headers.get("content-type", "")


def test_external_404_handling():
    """Test that non-existent endpoints return 404."""
    response = requests.get(f"{API_BASE_URL}/nonexistent-endpoint")
    assert response.status_code == 404


def test_external_response_times():
    """Test that endpoints respond in a reasonable time."""
    endpoints = ["/", "/health", "/info"]

    for endpoint in endpoints:
        start_time = time.time()
        response = requests.get(f"{API_BASE_URL}{endpoint}")
        elapsed_time = time.time() - start_time

        assert response.status_code == 200
        assert elapsed_time < 1.0, f"Endpoint {endpoint} took {elapsed_time:.2f}s"


def test_external_multiple_requests():
    """Test that the server can handle multiple sequential requests."""
    for i in range(5):
        response = requests.get(f"{API_BASE_URL}/health")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"
