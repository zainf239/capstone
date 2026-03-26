# Server Management Scripts

Convenience scripts for running the FastAPI server with auto-reload and logging.

## Windows (PowerShell) Scripts

### `.\start_server.ps1`
**Interactive mode** - Runs the server in the foreground with output to both terminal and log file.

```powershell
.\start_server.ps1
```

- Server output appears in terminal
- Also logged to `logs/server.log`
- Auto-reloads when files in `src/` change
- Press Ctrl+C to stop

**Use this when:** You want to see server output in real-time while developing.

---

### `.\start_server_bg.ps1`
**Background mode** - Runs the server in the background, returns control to your terminal.

```powershell
.\start_server_bg.ps1
```

- Server runs in background
- All output goes to `logs/server.log`
- Auto-reloads when files in `src/` change
- Returns immediately so you can run other commands

**Use this when:** You want to run tests or other commands while the server is running.

---

### `.\stop_server.ps1`
Stops the background server started with `start_server_bg.ps1`.

```powershell
.\stop_server.ps1
```

---

### `.\view_logs.ps1`
View server logs in real-time.

```powershell
.\view_logs.ps1
```

- Shows live server output
- Press Ctrl+C to exit viewing (server keeps running)

---

## Common Workflows

### Development Workflow (Interactive)
```powershell
# Start server and watch output
.\start_server.ps1

# In another terminal, run tests
uv run pytest tests/external/test_api_external.py -v
```

### Testing Workflow (Background)
```powershell
# Start server in background
.\start_server_bg.ps1

# Run tests
uv run pytest tests/external/test_api_external.py -v

# View logs if needed
.\view_logs.ps1

# Stop server when done
.\stop_server.ps1
```

### Check Server Logs
```powershell
# View live logs
.\view_logs.ps1

# Or view recent entries
Get-Content logs\server.log -Tail 50

# Or open in notepad
notepad logs\server.log
```

## API Access

When the server is running:
- **API Base URL:** http://localhost:8000
- **Interactive Docs:** http://localhost:8000/docs
- **Health Check:** http://localhost:8000/health

## Auto-Reload

The server automatically reloads when you modify files in the `src/` directory:
- Changes to Python files trigger a reload
- No need to manually restart
- Watch the logs to see reload messages

## Log Files

- **Location:** `logs/server.log`
- **Contents:** All server output (stdout + stderr)
- **Rotation:** Manually managed (delete/archive old logs as needed)
