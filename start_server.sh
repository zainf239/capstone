#!/bin/bash
# Convenience script to start the FastAPI server with auto-reload
# Output is logged to logs/server.log

# Get the project root directory
PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$PROJECT_ROOT"

# Create logs directory if it doesn't exist
mkdir -p logs

# Log file path
LOG_FILE="logs/server.log"

# Print startup message
echo "Starting FastAPI server with auto-reload..."
echo "Log file: $LOG_FILE"
echo "API will be available at: http://localhost:8000"
echo "API docs at: http://localhost:8000/docs"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

# Start uvicorn with reload, logging both stdout and stderr
uv run uvicorn src.api.main:app \
    --host 0.0.0.0 \
    --port 8000 \
    --reload \
    --reload-dir src \
    --log-level info \
    > >(tee "$LOG_FILE") 2>&1
