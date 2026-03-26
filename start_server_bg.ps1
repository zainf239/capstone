# Background version - starts server in background and returns control
# Use this when you want to run other commands while server is running

# Get the project root directory
$ProjectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $ProjectRoot

# Create logs directory if it doesn't exist
New-Item -ItemType Directory -Force -Path "logs" | Out-Null

# Log file path
$LogFile = "logs\server.log"
$PidFile = "logs\server.pid"

# Check if server is already running
if (Test-Path $PidFile) {
    $OldPid = Get-Content $PidFile
    if (Get-Process -Id $OldPid -ErrorAction SilentlyContinue) {
        Write-Host "Server is already running (PID: $OldPid)" -ForegroundColor Yellow
        Write-Host "To stop it, run: .\stop_server.ps1"
        exit 1
    } else {
        # PID file exists but process is dead, clean it up
        Remove-Item $PidFile
    }
}

# Create/clear the log file
"" | Out-File $LogFile

# Start the server as a background job
$Job = Start-Job -ScriptBlock {
    param($ProjectRoot)
    Set-Location $ProjectRoot
    uv run uvicorn src.api.main:app `
        --host 0.0.0.0 `
        --port 8000 `
        --reload `
        --reload-dir src `
        --log-level info 2>&1
} -ArgumentList $ProjectRoot

# Get the process ID from the job
Start-Sleep -Seconds 2
$Process = Get-Process | Where-Object { $_.ProcessName -eq "python" -and $_.Id -gt $Job.Id } | Select-Object -First 1

if ($Process) {
    $Process.Id | Out-File $PidFile
    $ServerPid = $Process.Id
} else {
    # Fallback: save job ID
    $Job.Id | Out-File $PidFile
    $ServerPid = $Job.Id
}

# Redirect job output to log file
Start-Job -ScriptBlock {
    param($Job, $LogFile)
    Receive-Job -Job $Job -Wait *>&1 | Out-File -FilePath $LogFile -Append
} -ArgumentList $Job, $LogFile | Out-Null

# Wait a moment for server to start
Start-Sleep -Seconds 3

# Verify log file was created
if (Test-Path $LogFile) {
    $LogStatus = "Log: $LogFile"
} else {
    $LogStatus = "Log: Waiting for output..."
}

# Display status message
Write-Host ""
Write-Host "FastAPI Server Started (PID: $ServerPid)" -ForegroundColor Green
Write-Host "$LogStatus" -ForegroundColor Gray
Write-Host ""
Write-Host "API Access:" -ForegroundColor Cyan
Write-Host "  http://localhost:8000" -ForegroundColor White
Write-Host "  http://localhost:8000/docs" -ForegroundColor White
Write-Host "  http://localhost:8000/health" -ForegroundColor White
Write-Host ""
Write-Host "Commands:" -ForegroundColor Cyan
Write-Host "  .\view_logs.ps1 - View logs" -ForegroundColor Yellow
Write-Host "  Get-Content logs\server.log -Tail 20 - View recent logs" -ForegroundColor Yellow
Write-Host "  .\stop_server.ps1 - Stop server" -ForegroundColor Yellow
Write-Host ""
