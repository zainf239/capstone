# Stop the background server

$ProjectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $ProjectRoot

$PidFile = "logs\server.pid"

if (-not (Test-Path $PidFile)) {
    Write-Host "No server PID file found" -ForegroundColor Yellow
    exit 1
}

$ServerPid = Get-Content $PidFile

# Try to stop the process
$Process = Get-Process -Id $ServerPid -ErrorAction SilentlyContinue
if ($Process) {
    Write-Host "Stopping server (PID: $ServerPid)..." -ForegroundColor White
    Stop-Process -Id $ServerPid -Force
    Start-Sleep -Seconds 2
}

# Also stop any uvicorn/python processes on port 8000
$PortProcesses = Get-NetTCPConnection -LocalPort 8000 -ErrorAction SilentlyContinue
if ($PortProcesses) {
    $PortProcesses | ForEach-Object {
        Stop-Process -Id $_.OwningProcess -Force -ErrorAction SilentlyContinue
    }
}

# Stop any background jobs
Get-Job | Where-Object { $_.State -eq "Running" } | Stop-Job
Get-Job | Remove-Job

# Clean up PID file
Remove-Item $PidFile -ErrorAction SilentlyContinue

Write-Host "Server stopped" -ForegroundColor Green
