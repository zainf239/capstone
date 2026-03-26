"""Configuration settings for the RAG system."""

from pathlib import Path
from typing import Optional

# Project paths
PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / "data"
VECTOR_STORE_DIR = DATA_DIR / "vector_store"

# Ensure directories exist
DATA_DIR.mkdir(exist_ok=True)
VECTOR_STORE_DIR.mkdir(exist_ok=True)

# RAG Configuration
TOP_K_RETRIEVAL = 5  # Number of documents to retrieve
TEMPERATURE = 0.7    # LLM temperature for answer generation
MAX_TOKENS = 500     # Max tokens for generated answers

# Data sources
WIKIPEDIA_PASSAGES_URL = "hf://datasets/rag-datasets/rag-mini-wikipedia/data/passages.parquet/part.0.parquet"
TEST_QUESTIONS_URL = "hf://datasets/rag-datasets/rag-mini-wikipedia/data/test.parquet/part.0.parquet"

# API Configuration
API_HOST = "0.0.0.0"
API_PORT = 8000
API_TITLE = "Wikipedia RAG System"
API_VERSION = "0.1.0"
API_DESCRIPTION = "A Retrieval-Augmented Generation system for Wikipedia articles"
