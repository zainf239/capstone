"""External tests for retrieval/query API endpoints.

These tests require:
1. API server running on localhost:8000
2. Data already ingested (run test_ingestion_external.py first)

To run:
1. Terminal 1: python src/api/main.py
2. Terminal 2: pytest tests/external/test_ingestion_external.py::test_external_full_ingestion_pipeline -v -s
3. Terminal 2: pytest tests/external/test_retrieval_external.py -v -s
"""

import requests
import pytest


API_BASE_URL = "http://localhost:8000"


def check_server_running():
    """Check if the API server is running."""
    try:
        response = requests.get(f"{API_BASE_URL}/health", timeout=2)
        return response.status_code == 200
    except requests.exceptions.RequestException:
        return False


def check_index_exists():
    """Check if vector index has been ingested."""
    try:
        response = requests.get(f"{API_BASE_URL}/ingest/exists", timeout=2)
        return response.json().get("exists", False)
    except:
        return False


@pytest.fixture(scope="module", autouse=True)
def verify_server():
    """Verify that the server is running."""
    if not check_server_running():
        pytest.skip(
            "API server is not running. Start it with: python src/api/main.py"
        )


@pytest.fixture(scope="module", autouse=True)
def verify_index():
    """Verify that data has been ingested."""
    if not check_index_exists():
        pytest.skip(
            "No index found. Run ingestion first: "
            "pytest tests/external/test_ingestion_external.py::test_external_full_ingestion_pipeline -v -s"
        )


def test_external_query_ready():
    """Test the /query/ready endpoint."""
    response = requests.get(f"{API_BASE_URL}/query/ready")
    assert response.status_code == 200

    data = response.json()
    assert "ready" in data
    assert "index_exists" in data
    assert data["ready"] == True
    assert data["index_exists"] == True


def test_external_query_stats():
    """Test the /query/stats endpoint."""
    response = requests.get(f"{API_BASE_URL}/query/stats")
    assert response.status_code == 200

    data = response.json()
    assert "loaded" in data
    assert "num_nodes" in data
    assert data["num_nodes"] > 0


def test_external_simple_query():
    """Test a simple query for Wikipedia content."""
    query_data = {
        "query": "What is Python programming language?"
    }

    response = requests.post(f"{API_BASE_URL}/query/", json=query_data)
    assert response.status_code == 200

    data = response.json()
    print(f"\nQuery: {data['query']}")
    print(f"Number of results: {data['num_results']}")

    assert "query" in data
    assert data["query"] == query_data["query"]
    assert "num_results" in data
    assert "results" in data
    assert len(data["results"]) > 0

    # Verify result structure
    first_result = data["results"][0]
    assert "text" in first_result
    assert "score" in first_result
    assert "metadata" in first_result
    assert "node_id" in first_result

    # Print first result for inspection
    print(f"\nTop result (score: {first_result['score']}):")
    print(f"Text preview: {first_result['text'][:200]}...")


def test_external_query_with_custom_top_k():
    """Test query with custom top_k parameter."""
    query_data = {
        "query": "artificial intelligence",
        "top_k": 3
    }

    response = requests.post(f"{API_BASE_URL}/query/", json=query_data)
    assert response.status_code == 200

    data = response.json()
    assert data["num_results"] <= 3
    assert len(data["results"]) <= 3


def test_external_query_different_topics():
    """Test queries on different topics to verify retrieval quality."""
    test_queries = [
        "computer science",
        "history of mathematics",
        "physics and quantum mechanics",
        "biology and genetics"
    ]

    for query_text in test_queries:
        query_data = {"query": query_text, "top_k": 5}

        response = requests.post(f"{API_BASE_URL}/query/", json=query_data)
        assert response.status_code == 200

        data = response.json()
        print(f"\n--- Query: '{query_text}' ---")
        print(f"Results: {data['num_results']}")

        assert data["num_results"] > 0
        assert len(data["results"]) <= 5

        # Verify scores are in descending order
        scores = [r["score"] for r in data["results"] if r["score"] is not None]
        if len(scores) > 1:
            assert scores == sorted(scores, reverse=True), "Scores should be in descending order"


def test_external_get_document_by_id():
    """Test retrieving a specific document by node ID."""
    # First, do a query to get a node ID
    query_data = {"query": "test query", "top_k": 1}
    response = requests.post(f"{API_BASE_URL}/query/", json=query_data)
    assert response.status_code == 200

    results = response.json()["results"]
    if len(results) > 0:
        node_id = results[0]["node_id"]

        # Now retrieve that specific document
        response = requests.get(f"{API_BASE_URL}/query/document/{node_id}")
        assert response.status_code == 200

        doc = response.json()
        assert "text" in doc
        assert "metadata" in doc
        assert "node_id" in doc
        assert doc["node_id"] == node_id


def test_external_query_empty_string():
    """Test that empty query is handled appropriately."""
    query_data = {"query": ""}

    response = requests.post(f"{API_BASE_URL}/query/", json=query_data)
    # Should either work (return results) or return validation error
    assert response.status_code in [200, 422]


def test_external_query_very_long_text():
    """Test query with a longer text passage."""
    long_query = " ".join(["information retrieval"] * 20)
    query_data = {"query": long_query, "top_k": 5}

    response = requests.post(f"{API_BASE_URL}/query/", json=query_data)
    assert response.status_code == 200

    data = response.json()
    assert data["num_results"] > 0


def test_external_query_response_time():
    """Test that queries respond in reasonable time."""
    import time

    query_data = {"query": "machine learning algorithms", "top_k": 5}

    start_time = time.time()
    response = requests.post(f"{API_BASE_URL}/query/", json=query_data)
    elapsed_time = time.time() - start_time

    assert response.status_code == 200
    assert elapsed_time < 5.0, f"Query took {elapsed_time:.2f}s (should be < 5s)"
    print(f"\nQuery completed in {elapsed_time:.2f} seconds")
