# Convenience script to start the FastAPI server with auto-reload
# Output is logged to logs/server.log

# Get the project root directory
$ProjectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $ProjectRoot

# Create logs directory if it doesn't exist
New-Item -ItemType Directory -Force -Path "logs" | Out-Null

# Log file path
$LogFile = "logs\server.log"

# Print startup message
Write-Host ""
Write-Host "Starting FastAPI Server..." -ForegroundColor Green
Write-Host "  API: http://localhost:8000" -ForegroundColor White
Write-Host "  Docs: http://localhost:8000/docs" -ForegroundColor White
Write-Host "  Press Ctrl+C to stop" -ForegroundColor Yellow
Write-Host ""

# Start uvicorn with reload, logging both stdout and stderr
uv run uvicorn src.api.main:app `
    --host 0.0.0.0 `
    --port 8000 `
    --reload `
    --reload-dir src `
    --log-level info *>&1 | Tee-Object -FilePath $LogFile
