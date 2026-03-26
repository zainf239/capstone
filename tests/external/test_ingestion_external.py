"""External tests for ingestion API endpoints.

These tests require the API server to be running on localhost:8000.
They test the full ingestion pipeline including:
- Loading data from HuggingFace
- Generating embeddings with Azure OpenAI
- Storing in vector database

To run:
1. Terminal 1: python src/api/main.py
2. Terminal 2: pytest tests/external/test_ingestion_external.py -v -s

Note: These tests are slow (~1-2 minutes) as they perform actual embedding generation.
"""

import requests
import pytest
import time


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


@pytest.fixture(scope="module")
def clean_index():
    """Clean up index before and after tests."""
    # Clean before tests
    try:
        requests.delete(f"{API_BASE_URL}/ingest/")
    except:
        pass

    yield

    # Optionally clean after tests (commented out to preserve for inspection)
    # try:
    #     requests.delete(f"{API_BASE_URL}/ingest/")
    # except:
    #     pass


def test_external_ingest_exists_endpoint():
    """Test checking if index exists."""
    response = requests.get(f"{API_BASE_URL}/ingest/exists")
    assert response.status_code == 200

    data = response.json()
    assert "exists" in data
    assert "path" in data
    assert isinstance(data["exists"], bool)


def test_external_ingest_status_endpoint():
    """Test getting ingestion status."""
    response = requests.get(f"{API_BASE_URL}/ingest/status")
    assert response.status_code == 200

    data = response.json()
    assert "index_exists" in data
    assert "stats" in data


def test_external_delete_nonexistent_index():
    """Test deleting when no index exists."""
    # First ensure index doesn't exist
    requests.delete(f"{API_BASE_URL}/ingest/")

    # Try to delete again
    response = requests.delete(f"{API_BASE_URL}/ingest/")
    assert response.status_code == 200

    data = response.json()
    assert data["status"] == "not_found"


def test_external_full_ingestion_pipeline(clean_index):
    """Test the complete ingestion pipeline.

    This is a comprehensive test that:
    1. Verifies index doesn't exist
    2. Triggers ingestion
    3. Verifies ingestion succeeded
    4. Checks index now exists
    5. Verifies stats are populated

    WARNING: This test takes 1-2 minutes to run as it:
    - Downloads ~1000 Wikipedia passages
    - Generates embeddings using Azure OpenAI
    - Stores vectors in database
    """
    # Step 1: Verify no index exists initially
    response = requests.get(f"{API_BASE_URL}/ingest/exists")
    initial_exists = response.json()["exists"]
    print(f"\nInitial index exists: {initial_exists}")

    if initial_exists:
        print("Deleting existing index...")
        delete_response = requests.delete(f"{API_BASE_URL}/ingest/")
        assert delete_response.status_code == 200

    # Step 2: Trigger ingestion
    print("Starting ingestion (this may take 1-2 minutes)...")
    start_time = time.time()

    response = requests.post(f"{API_BASE_URL}/ingest/")
    elapsed_time = time.time() - start_time

    print(f"Ingestion completed in {elapsed_time:.2f} seconds")

    # Step 3: Verify ingestion succeeded
    assert response.status_code == 200

    data = response.json()
    assert data["status"] == "success"
    assert "stats" in data

    stats = data["stats"]
    print(f"Ingestion stats: {stats}")

    # Step 4: Verify stats are populated
    assert stats["loaded"] == True
    assert stats["num_documents"] > 0
    assert stats["num_nodes"] > 0
    assert "embedding_model" in stats
    assert stats["embedding_model"] == "text-embedding-3-large"

    # Step 5: Verify index now exists
    response = requests.get(f"{API_BASE_URL}/ingest/exists")
    assert response.json()["exists"] == True

    # Step 6: Check status endpoint reflects loaded state
    response = requests.get(f"{API_BASE_URL}/ingest/status")
    status_data = response.json()
    assert status_data["index_exists"] == True
    assert status_data["stats"]["loaded"] == True


def test_external_ingest_idempotency():
    """Test that ingesting twice doesn't duplicate data.

    This test verifies that attempting to ingest when an index
    already exists returns appropriate message.
    """
    # First, ensure an index exists (may skip if previous test didn't run)
    exists_response = requests.get(f"{API_BASE_URL}/ingest/exists")
    if not exists_response.json()["exists"]:
        pytest.skip("No index exists, run full ingestion test first")

    # Try to ingest again
    response = requests.post(f"{API_BASE_URL}/ingest/")
    assert response.status_code == 200

    data = response.json()
    assert data["status"] == "already_exists"
    assert "already exists" in data["message"].lower()


def test_external_delete_existing_index():
    """Test deleting an existing index."""
    # First, ensure an index exists
    exists_response = requests.get(f"{API_BASE_URL}/ingest/exists")
    if not exists_response.json()["exists"]:
        pytest.skip("No index exists, run full ingestion test first")

    # Delete the index
    response = requests.delete(f"{API_BASE_URL}/ingest/")
    assert response.status_code == 200

    data = response.json()
    assert data["status"] == "deleted"

    # Verify it's gone
    exists_response = requests.get(f"{API_BASE_URL}/ingest/exists")
    assert exists_response.json()["exists"] == False
