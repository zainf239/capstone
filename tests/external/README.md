# External API Tests

These tests use the `requests` library to test the API from an external client perspective. They require the API server to be running.

## Running External Tests

### Option 1: Two Terminals

**Terminal 1 - Start the server:**
```bash
cd c:/Projects/da-rag-project-2026-starter-pack-main
uv run python src/api/main.py
```

**Terminal 2 - Run the tests:**
```bash
cd c:/Projects/da-rag-project-2026-starter-pack-main
uv run pytest tests/external/test_api_external.py -v
```

### Option 2: Background Server

**Start server in background:**
```bash
cd c:/Projects/da-rag-project-2026-starter-pack-main
uv run python src/api/main.py &
SERVER_PID=$!
```

**Run tests:**
```bash
uv run pytest tests/external/test_api_external.py -v
```

**Stop server:**
```bash
kill $SERVER_PID
```

## What These Tests Verify

- API is accessible over HTTP
- All endpoints respond correctly
- Response formats are correct
- Response times are acceptable
- Server handles multiple requests
- Error handling (404s, etc.)
