"""Pytest configuration and fixtures for RAG system tests."""

import pytest
from fastapi.testclient import TestClient
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))


@pytest.fixture
def test_client():
    """Fixture providing a FastAPI test client.

    This client can be used for internal API testing without
    starting an actual server.
    """
    from api.main import app
    return TestClient(app)


@pytest.fixture
def api_base_url():
    """Fixture providing the base URL for external API tests.

    This assumes the server is running on localhost:8000.
    Update this if your server runs elsewhere.
    """
    return "http://localhost:8000"
