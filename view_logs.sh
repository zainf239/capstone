#!/bin/bash
# View the server logs in real-time

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$PROJECT_ROOT"

LOG_FILE="logs/server.log"

if [ ! -f "$LOG_FILE" ]; then
    echo "Log file not found: $LOG_FILE"
    echo "Start the server first with ./start_server.sh or ./start_server_bg.sh"
    exit 1
fi

echo "Showing server logs (Ctrl+C to exit)..."
echo ""
tail -f "$LOG_FILE"
