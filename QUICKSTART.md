# Quick Start Guide

Get your RAG system up and running in 5 minutes!

## Prerequisites

- Python 3.13+
- Azure CLI installed
- Access to Azure OpenAI services (AI Lab)
- UV package manager

## Step-by-Step Setup

### 1. Authenticate with Azure (1 minute)

```powershell
azd auth login --scope api://ailab/Model.Access
```

This opens your browser for authentication. Sign in with your Azure credentials.

### 2. Install Dependencies (1 minute)

```powershell
# Create virtual environment and install dependencies
uv venv
uv sync
```

### 3. Start the Server (30 seconds)

```powershell
# Start in background mode
.\start_server_bg.ps1
```

You should see:
```
FastAPI Server Started (PID: xxxxx)

API Access:
  http://localhost:8000
  http://localhost:8000/docs
  http://localhost:8000/health
```

### 4. Ingest Wikipedia Data (2 minutes)

```powershell
# Trigger data ingestion
Invoke-WebRequest -Method POST http://localhost:8000/ingest/
```

This downloads ~1000 Wikipedia passages and generates embeddings. It takes about 1-2 minutes.

### 5. Test the RAG System (30 seconds)

```powershell
# Ask a question
Invoke-WebRequest -Method POST -Uri http://localhost:8000/generate/ `
  -ContentType "application/json" `
  -Body '{"query":"What is Python programming language?"}'
```

You should get a JSON response with an answer and source documents!

## Next Steps

### Explore with Notebooks

```powershell
uv run jupyter notebook notebooks/
```

Run the notebooks in order:
1. **01_ingestion_observability.ipynb** - See how data was ingested
2. **02_retrieval_observability.ipynb** - Test document retrieval
3. **03_rag_observability.ipynb** - Explore answer generation
4. **04_evaluation.ipynb** - Evaluate system quality

### Run Tests

```powershell
# Run internal tests (fast)
uv run pytest tests/ -v

# Run external API tests (requires running server)
uv run pytest tests/external/ -v -s
```

### View API Documentation

Visit http://localhost:8000/docs in your browser for interactive API documentation.

### View Logs

```powershell
# View live logs
.\view_logs.ps1

# Or view recent entries
Get-Content logs\server.log -Tail 50
```

## Common Tasks

### Stop the Server

```powershell
.\stop_server.ps1
```

### Delete and Re-ingest Data

```powershell
# Delete existing index
Invoke-WebRequest -Method DELETE http://localhost:8000/ingest/

# Re-ingest
Invoke-WebRequest -Method POST http://localhost:8000/ingest/
```

### Query for Similar Documents

```powershell
Invoke-WebRequest -Method POST -Uri http://localhost:8000/query/ `
  -ContentType "application/json" `
  -Body '{"query":"machine learning","top_k":3}'
```

### Generate Answer with Custom Parameters

```powershell
Invoke-WebRequest -Method POST -Uri http://localhost:8000/generate/ `
  -ContentType "application/json" `
  -Body '{"query":"Explain quantum computing","top_k":5,"temperature":0.3,"max_tokens":300}'
```

## Troubleshooting

### "Connection refused" error
The server isn't running. Start it with:
```powershell
.\start_server_bg.ps1
```

### "No index found" error
Data hasn't been ingested. Run:
```powershell
Invoke-WebRequest -Method POST http://localhost:8000/ingest/
```

### Authentication errors
Re-login to Azure:
```powershell
azd auth logout
azd auth login --scope api://ailab/Model.Access
```

### Import errors
Reinstall dependencies:
```powershell
uv sync --reinstall
```

## Architecture Overview

```
User Question
    ↓
1. Embedding (Azure OpenAI text-embedding-3-large)
    ↓
2. Vector Search (LlamaIndex + Local Storage)
    ↓
3. Retrieve Top-K Documents
    ↓
4. Construct Augmented Prompt
    ↓
5. Generate Answer (Azure OpenAI GPT-4o)
    ↓
Answer + Sources
```

## What's Happening Under the Hood

1. **Ingestion:**
   - Downloads Wikipedia passages from HuggingFace
   - Chunks text into 512-token segments
   - Generates embeddings for each chunk
   - Stores vectors in local database

2. **Retrieval:**
   - Converts user query to embedding
   - Performs vector similarity search
   - Returns top-K most relevant chunks

3. **Generation:**
   - Constructs prompt with query + context
   - Sends to GPT-4o for answer synthesis
   - Returns answer with source attribution

## Key Features

- ✅ Local vector storage (no external vector DB needed)
- ✅ Secure Azure OpenAI access
- ✅ Auto-reload development server
- ✅ Comprehensive testing (internal + external API tests)
- ✅ Jupyter notebooks for observability
- ✅ Evaluation metrics and analysis
- ✅ FastAPI with auto-generated docs

## Need Help?

- **README**: `README.md` - Full documentation
- **API Docs**: http://localhost:8000/docs (when server running)
- **Server Scripts**: `SERVER_SCRIPTS.md` - Server management
- **Notebooks**: `notebooks/README.md` - Notebook guide
- **Testing**: `docs/testing.md` - Testing guide

## Example Questions to Try

- "What is artificial intelligence?"
- "Explain quantum mechanics"
- "How does DNA replication work?"
- "What is the theory of relativity?"
- "Describe machine learning algorithms"

Happy RAGing! 🚀
