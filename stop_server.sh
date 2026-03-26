#!/bin/bash
# Stop the background server

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$PROJECT_ROOT"

PID_FILE="logs/server.pid"

if [ ! -f "$PID_FILE" ]; then
    echo "No server PID file found. Server may not be running."
    exit 1
fi

SERVER_PID=$(cat "$PID_FILE")

if ps -p "$SERVER_PID" > /dev/null 2>&1; then
    echo "Stopping server (PID: $SERVER_PID)..."
    kill "$SERVER_PID"

    # Wait for process to die
    sleep 2

    if ps -p "$SERVER_PID" > /dev/null 2>&1; then
        echo "Process didn't stop gracefully, forcing..."
        kill -9 "$SERVER_PID"
    fi

    echo "Server stopped."
else
    echo "Server process (PID: $SERVER_PID) is not running."
fi

# Clean up PID file
rm "$PID_FILE"
