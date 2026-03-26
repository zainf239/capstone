# Observability Notebooks

This directory contains Jupyter notebooks for exploring and observing the RAG system at each stage of the pipeline.

## Prerequisites

1. **Start the API server:**
   ```powershell
   .\start_server_bg.ps1
   ```

2. **Launch Jupyter:**
   ```powershell
   uv run jupyter notebook notebooks/
   ```

## Notebooks Overview

### 01_ingestion_observability.ipynb
**Purpose:** Observe the data ingestion pipeline

**What it demonstrates:**
- Loading Wikipedia passages from HuggingFace
- Converting to LlamaIndex documents
- Generating embeddings with Azure OpenAI
- Storing vectors in local database
- Viewing ingestion statistics

**Run this first** to set up the vector database.

**Estimated time:** 2-3 minutes (includes actual ingestion)

---

### 02_retrieval_observability.ipynb
**Purpose:** Observe the retrieval/search system

**What it demonstrates:**
- Querying the vector store
- Viewing relevance scores
- Comparing different queries
- Testing various top_k values
- Inspecting individual documents

**Prerequisites:** Data must be ingested (run notebook 01 first)

**Estimated time:** 5-10 minutes

---

### 03_rag_observability.ipynb
**Purpose:** Observe the complete RAG pipeline

**What it demonstrates:**
- End-to-end RAG: query → retrieve → generate
- Viewing generated answers
- Inspecting source documents used
- Testing different parameters (temperature, top_k, max_tokens)
- Comparing answers across questions
- Performance analysis

**Prerequisites:** Data must be ingested (run notebook 01 first)

**Estimated time:** 10-15 minutes

**Note:** This notebook makes real calls to Azure OpenAI GPT-4o

---

### 04_evaluation.ipynb
**Purpose:** Comprehensive evaluation of RAG system quality

**What it demonstrates:**
- Loading test questions from HuggingFace dataset
- Evaluating answer quality metrics
- Performance analysis (response times)
- Statistical analysis and visualization
- Recommendations for improvement

**Prerequisites:** Data must be ingested (run notebook 01 first)

**Estimated time:** 15-20 minutes (evaluates multiple questions)

**Note:** This notebook makes multiple calls to Azure OpenAI

---

## Typical Workflow

### First Time Setup
```powershell
# 1. Start server
.\start_server_bg.ps1

# 2. Launch Jupyter
uv run jupyter notebook notebooks/

# 3. Run notebooks in order:
#    - 01_ingestion_observability.ipynb (ingest data)
#    - 02_retrieval_observability.ipynb (test retrieval)
#    - 03_rag_observability.ipynb (test RAG)
#    - 04_evaluation.ipynb (evaluate system)
```

### Exploration/Development
```powershell
# Server already running, data already ingested

uv run jupyter notebook notebooks/

# Open any notebook and explore:
#   - Try custom queries in notebook 02
#   - Test different parameters in notebook 03
#   - Run evaluation on new questions in notebook 04
```

## Tips

### Viewing Output
- All notebooks display results inline
- Charts and visualizations use matplotlib
- Results can be exported to CSV for further analysis

### Customization
Each notebook has sections for custom exploration:
- Change queries to test
- Adjust parameters (top_k, temperature, max_tokens)
- Modify visualizations
- Export data in different formats

### Troubleshooting

**"Connection refused" errors:**
- Ensure API server is running: `.\start_server_bg.ps1`
- Check server health: `Invoke-WebRequest http://localhost:8000/health`

**"No index found" errors:**
- Run `01_ingestion_observability.ipynb` first to ingest data

**Kernel errors:**
- Restart kernel: Kernel → Restart
- Reinstall dependencies: `uv sync`

**Slow performance:**
- Reduce number of questions in evaluation
- Lower top_k value for faster retrieval
- Use smaller max_tokens for faster generation

## Data Privacy

These notebooks use:
- Local vector database (stored in `data/vector_store/`)
- Azure OpenAI API (for embeddings and completions)
- HuggingFace datasets (public Wikipedia data)

No data is sent to third parties other than Azure OpenAI for model inference.

## Notebook Contents

### Code Cells
Run cells with `Shift+Enter` or click the "Run" button.

### Markdown Cells
Documentation and explanations (like this cell).

### Visualizations
Charts are displayed inline using matplotlib.

### Results
Results are displayed below each cell after execution.

## Next Steps

After exploring these notebooks:
1. Review the evaluation results in `04_evaluation.ipynb`
2. Adjust system parameters based on recommendations
3. Re-run evaluation to measure improvements
4. Explore custom use cases with your own questions

## Additional Resources

- Main README: `../README.md`
- API Documentation: http://localhost:8000/docs (when server is running)
- Testing Guide: `../docs/testing.md`
- Architecture Overview: `../docs/architecture.md`
