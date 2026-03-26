#!/bin/bash
# Background version - starts server in background and returns control
# Use this when you want to run other commands while server is running

# Get the project root directory
PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$PROJECT_ROOT"

# Create logs directory if it doesn't exist
mkdir -p logs

# Log file path
LOG_FILE="logs/server.log"

# PID file to track the server process
PID_FILE="logs/server.pid"

# Check if server is already running
if [ -f "$PID_FILE" ]; then
    OLD_PID=$(cat "$PID_FILE")
    if ps -p "$OLD_PID" > /dev/null 2>&1; then
        echo "Server is already running (PID: $OLD_PID)"
        echo "To stop it, run: ./stop_server.sh"
        exit 1
    else
        # PID file exists but process is dead, clean it up
        rm "$PID_FILE"
    fi
fi

# Clear the log file
> "$LOG_FILE"

# Start the server in background
nohup uv run uvicorn src.api.main:app \
    --host 0.0.0.0 \
    --port 8000 \
    --reload \
    --reload-dir src \
    --log-level info \
    >> "$LOG_FILE" 2>&1 &

# Save the PID
SERVER_PID=$!
echo $SERVER_PID > "$PID_FILE"

echo "FastAPI server started in background (PID: $SERVER_PID)"
echo "Log file: $LOG_FILE"
echo "API available at: http://localhost:8000"
echo "API docs at: http://localhost:8000/docs"
echo ""
echo "To view logs: tail -f $LOG_FILE"
echo "To stop server: ./stop_server.sh"
