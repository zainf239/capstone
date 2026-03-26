"""Data ingestion module for loading Wikipedia passages into vector store.

This module handles:
- Loading Wikipedia passages from HuggingFace datasets
- Converting to LlamaIndex Document format
- Generating embeddings using Azure OpenAI
- Storing in local vector database
"""

import sys
from pathlib import Path
from typing import List, Dict, Any, Optional
import pandas as pd
from datasets import load_dataset

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from llama_index.core import Document, VectorStoreIndex, StorageContext
from llama_index.core import Settings
from llama_index.core.node_parser import SentenceSplitter

from llamaindex_models import get_embedding_model
from config import WIKIPEDIA_PASSAGES_URL, VECTOR_STORE_DIR


class WikipediaIngestion:
    """Handles ingestion of Wikipedia passages into vector store."""

    def __init__(self):
        """Initialize the ingestion pipeline."""
        self.vector_store_path = VECTOR_STORE_DIR
        self.embedding_model = get_embedding_model("text-embedding-3-large")
        self.index: Optional[VectorStoreIndex] = None
        self.stats: Dict[str, Any] = {
            "loaded": False,
            "num_documents": 0,
            "num_nodes": 0,
            "source": None
        }

    def load_wikipedia_passages(self) -> pd.DataFrame:
        """Load Wikipedia passages from HuggingFace dataset.

        Returns:
            DataFrame with Wikipedia passages
        """
        print(f"Loading dataset from: {WIKIPEDIA_PASSAGES_URL}")

        # Load dataset from HuggingFace
        dataset = load_dataset("parquet", data_files=WIKIPEDIA_PASSAGES_URL)

        # Convert to pandas DataFrame
        df = dataset["train"].to_pandas()

        print(f"Loaded {len(df)} passages")
        return df

    def create_documents(self, df: pd.DataFrame) -> List[Document]:
        """Convert DataFrame to LlamaIndex Document objects.

        Args:
            df: DataFrame with Wikipedia passages

        Returns:
            List of Document objects
        """
        documents = []

        for idx, row in df.iterrows():
            # Create metadata from available columns
            metadata = {}
            for col in df.columns:
                if col != "text" and col != "passage":  # Skip text content
                    metadata[col] = row[col]

            # Determine which column contains the text
            text_content = None
            if "text" in df.columns:
                text_content = row["text"]
            elif "passage" in df.columns:
                text_content = row["passage"]
            elif "content" in df.columns:
                text_content = row["content"]

            if text_content and isinstance(text_content, str) and len(text_content) > 0:
                doc = Document(
                    text=text_content,
                    metadata=metadata,
                    id_=str(idx)
                )
                documents.append(doc)

        print(f"Created {len(documents)} documents")
        return documents

    def build_index(self, documents: List[Document]) -> VectorStoreIndex:
        """Build vector store index from documents.

        Args:
            documents: List of Document objects

        Returns:
            VectorStoreIndex with embedded documents
        """
        print("Building vector store index...")

        # Configure LlamaIndex settings to use our embedding model
        Settings.embed_model = self.embedding_model

        # Create node parser
        node_parser = SentenceSplitter(chunk_size=512, chunk_overlap=50)

        # Create index
        index = VectorStoreIndex.from_documents(
            documents,
            transformations=[node_parser],
            show_progress=True
        )

        # Persist to disk
        print(f"Persisting index to: {self.vector_store_path}")
        index.storage_context.persist(persist_dir=str(self.vector_store_path))

        print("Index built successfully")
        return index

    def ingest(self) -> Dict[str, Any]:
        """Run the full ingestion pipeline.

        Returns:
            Dictionary with ingestion statistics
        """
        try:
            # Load data
            df = self.load_wikipedia_passages()

            # Convert to documents
            documents = self.create_documents(df)

            # Build index
            self.index = self.build_index(documents)

            # Update stats
            self.stats = {
                "loaded": True,
                "num_documents": len(documents),
                "num_nodes": len(self.index.docstore.docs),
                "source": WIKIPEDIA_PASSAGES_URL,
                "vector_store_path": str(self.vector_store_path),
                "embedding_model": "text-embedding-3-large"
            }

            return self.stats

        except Exception as e:
            error_stats = {
                "loaded": False,
                "error": str(e),
                "error_type": type(e).__name__
            }
            return error_stats

    def load_existing_index(self) -> Optional[VectorStoreIndex]:
        """Load an existing index from disk.

        Returns:
            VectorStoreIndex if exists, None otherwise
        """
        from llama_index.core import load_index_from_storage

        try:
            print(f"Loading existing index from: {self.vector_store_path}")

            # Configure embedding model
            Settings.embed_model = self.embedding_model

            # Load storage context
            storage_context = StorageContext.from_defaults(
                persist_dir=str(self.vector_store_path)
            )

            # Load index
            index = load_index_from_storage(storage_context)

            self.index = index
            self.stats = {
                "loaded": True,
                "num_nodes": len(index.docstore.docs),
                "vector_store_path": str(self.vector_store_path),
                "embedding_model": "text-embedding-3-large"
            }

            print("Index loaded successfully")
            return index

        except Exception as e:
            print(f"Could not load index: {e}")
            return None

    def get_stats(self) -> Dict[str, Any]:
        """Get current ingestion statistics.

        Returns:
            Dictionary with statistics
        """
        return self.stats

    def index_exists(self) -> bool:
        """Check if vector store index exists on disk.

        Returns:
            True if index exists, False otherwise
        """
        # Check for index files
        docstore_file = self.vector_store_path / "docstore.json"
        return docstore_file.exists()
