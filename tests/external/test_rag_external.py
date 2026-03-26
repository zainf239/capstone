"""External tests for RAG (answer generation) API endpoints.

These tests require:
1. API server running on localhost:8000
2. Data already ingested
3. Azure OpenAI access configured

To run:
1. Terminal 1: python src/api/main.py
2. Terminal 2: Ensure data is ingested
3. Terminal 2: pytest tests/external/test_rag_external.py -v -s

Note: These tests call Azure OpenAI and may take time and incur costs.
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


def test_external_generate_ready():
    """Test the /generate/ready endpoint."""
    response = requests.get(f"{API_BASE_URL}/generate/ready")
    assert response.status_code == 200

    data = response.json()
    assert "ready" in data
    assert data["ready"] == True
    assert data["retrieval_ready"] == True
    assert data["llm_ready"] == True


def test_external_simple_question():
    """Test generating an answer for a simple question."""
    request_data = {
        "query": "What is Python programming language?"
    }

    print(f"\nGenerating answer for: {request_data['query']}")

    response = requests.post(f"{API_BASE_URL}/generate/", json=request_data)
    assert response.status_code == 200

    data = response.json()
    print(f"\nAnswer: {data['answer']}")
    print(f"Number of sources: {data['num_sources']}")

    # Verify response structure
    assert "answer" in data
    assert "query" in data
    assert "num_sources" in data
    assert "sources" in data
    assert "metadata" in data

    # Verify content
    assert data["query"] == request_data["query"]
    assert len(data["answer"]) > 0
    assert data["num_sources"] > 0
    assert len(data["sources"]) > 0

    # Verify metadata
    metadata = data["metadata"]
    assert metadata["retrieval_successful"] == True
    assert metadata["generation_successful"] == True
    assert metadata["model"] == "gpt-4o"


def test_external_generate_with_custom_parameters():
    """Test generation with custom top_k and temperature."""
    request_data = {
        "query": "What is machine learning?",
        "top_k": 3,
        "temperature": 0.3,
        "max_tokens": 200
    }

    response = requests.post(f"{API_BASE_URL}/generate/", json=request_data)
    assert response.status_code == 200

    data = response.json()
    assert data["num_sources"] <= 3
    assert data["metadata"]["temperature"] == 0.3
    assert data["metadata"]["max_tokens"] == 200


def test_external_multiple_questions():
    """Test generating answers for multiple different questions."""
    test_questions = [
        "What is artificial intelligence?",
        "Explain quantum computing.",
        "What is the theory of relativity?",
        "How does DNA replication work?"
    ]

    for question in test_questions:
        request_data = {"query": question}

        print(f"\n--- Question: {question} ---")

        response = requests.post(f"{API_BASE_URL}/generate/", json=request_data)
        assert response.status_code == 200

        data = response.json()
        print(f"Answer length: {len(data['answer'])} chars")
        print(f"Sources used: {data['num_sources']}")

        assert len(data["answer"]) > 0
        assert data["num_sources"] > 0


def test_external_with_test_questions():
    """Test using actual test questions from the dataset."""
    # Load a few test questions
    try:
        from ailab.test_questions import get_sample_questions
        questions = get_sample_questions(3)
    except Exception as e:
        pytest.skip(f"Could not load test questions: {e}")

    for i, q in enumerate(questions, 1):
        question_text = q["question"]
        request_data = {"query": question_text}

        print(f"\n=== Test Question {i} ===")
        print(f"Q: {question_text}")

        response = requests.post(f"{API_BASE_URL}/generate/", json=request_data)
        assert response.status_code == 200

        data = response.json()
        print(f"A: {data['answer'][:200]}...")
        print(f"Sources: {data['num_sources']}")

        if q.get("expected_answer"):
            print(f"Expected: {q['expected_answer'][:100]}...")

        assert len(data["answer"]) > 0


def test_external_batch_generation():
    """Test batch generation endpoint."""
    queries = [
        "What is computer science?",
        "Explain photosynthesis.",
        "What is the speed of light?"
    ]

    response = requests.post(f"{API_BASE_URL}/generate/batch", json=queries)
    assert response.status_code == 200

    data = response.json()
    assert "num_queries" in data
    assert "results" in data
    assert data["num_queries"] == len(queries)
    assert len(data["results"]) == len(queries)

    # Check each result
    for i, result in enumerate(data["results"]):
        print(f"\nQuery {i+1}: {queries[i]}")
        if "answer" in result and result["answer"]:
            print(f"Answer: {result['answer'][:100]}...")
        elif "error" in result:
            print(f"Error: {result['error']}")


def test_external_answer_quality_check():
    """Test that answers are coherent and relevant."""
    request_data = {
        "query": "What is the Pythagorean theorem?",
        "top_k": 5
    }

    response = requests.post(f"{API_BASE_URL}/generate/", json=request_data)
    assert response.status_code == 200

    data = response.json()
    answer = data["answer"].lower()

    print(f"\nQuestion: {request_data['query']}")
    print(f"Answer: {data['answer']}")

    # Basic quality checks
    assert len(answer) > 50, "Answer should be substantial"
    assert len(data["sources"]) > 0, "Should have sources"

    # The answer should be a coherent response, not an error message
    assert "error" not in answer
    assert "failed" not in answer


def test_external_response_time():
    """Test that answer generation responds in reasonable time."""
    import time

    request_data = {"query": "What is biology?", "top_k": 3}

    start_time = time.time()
    response = requests.post(f"{API_BASE_URL}/generate/", json=request_data)
    elapsed_time = time.time() - start_time

    assert response.status_code == 200
    # RAG with LLM call should complete within 30 seconds
    assert elapsed_time < 30.0, f"Generation took {elapsed_time:.2f}s (should be < 30s)"
    print(f"\nAnswer generation completed in {elapsed_time:.2f} seconds")
