# View the server logs in real-time

$ProjectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $ProjectRoot

$LogFile = "logs\server.log"

if (-not (Test-Path $LogFile)) {
    Write-Host "Log file not found: $LogFile" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "This can happen if:" -ForegroundColor Gray
    Write-Host "  - Server hasn't been started yet" -ForegroundColor Gray
    Write-Host "  - Server just started and hasn't written output yet (wait a few seconds)" -ForegroundColor Gray
    Write-Host ""
    Write-Host "Start the server with: .\start_server.ps1 or .\start_server_bg.ps1" -ForegroundColor White
    exit 1
}

Write-Host "Viewing logs (Press Ctrl+C to exit)..." -ForegroundColor Green
Write-Host ""

# Use Get-Content with -Wait to tail the file
Get-Content $LogFile -Wait
