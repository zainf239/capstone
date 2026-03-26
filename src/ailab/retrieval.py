"""Retrieval module for querying the vector store.

This module handles:
- Loading the existing vector index
- Generating embeddings for user queries
- Performing similarity search
- Returning top-K matching documents
"""

import sys
from pathlib import Path
from typing import List, Dict, Any, Optional

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from llama_index.core import VectorStoreIndex, StorageContext, load_index_from_storage
from llama_index.core import Settings
from llama_index.core.schema import NodeWithScore

from llamaindex_models import get_embedding_model
from config import VECTOR_STORE_DIR, TOP_K_RETRIEVAL


class WikipediaRetrieval:
    """Handles querying the vector store for relevant documents."""

    def __init__(self):
        """Initialize the retrieval system."""
        self.vector_store_path = VECTOR_STORE_DIR
        self.embedding_model = get_embedding_model("text-embedding-3-large")
        self.index: Optional[VectorStoreIndex] = None
        self.retriever = None

    def load_index(self) -> bool:
        """Load the vector index from disk.

        Returns:
            True if index loaded successfully, False otherwise
        """
        try:
            print(f"Loading index from: {self.vector_store_path}")

            # Configure embedding model
            Settings.embed_model = self.embedding_model

            # Load storage context
            storage_context = StorageContext.from_defaults(
                persist_dir=str(self.vector_store_path)
            )

            # Load index
            self.index = load_index_from_storage(storage_context)

            # Create retriever
            self.retriever = self.index.as_retriever(
                similarity_top_k=TOP_K_RETRIEVAL
            )

            print("Index loaded successfully")
            return True

        except Exception as e:
            print(f"Failed to load index: {e}")
            return False

    def index_exists(self) -> bool:
        """Check if vector store index exists on disk.

        Returns:
            True if index exists, False otherwise
        """
        docstore_file = self.vector_store_path / "docstore.json"
        return docstore_file.exists()

    def query(self, query_text: str, top_k: Optional[int] = None) -> List[Dict[str, Any]]:
        """Query the vector store for relevant documents.

        Args:
            query_text: The query string
            top_k: Number of results to return (defaults to config value)

        Returns:
            List of matching documents with scores
        """
        if self.index is None:
            if not self.load_index():
                raise RuntimeError("No index available. Run ingestion first.")

        # Update retriever with custom top_k if provided
        if top_k is not None:
            self.retriever = self.index.as_retriever(similarity_top_k=top_k)

        # Perform retrieval
        nodes: List[NodeWithScore] = self.retriever.retrieve(query_text)

        # Convert to serializable format
        results = []
        for node in nodes:
            result = {
                "text": node.node.get_content(),
                "score": float(node.score) if node.score is not None else None,
                "metadata": node.node.metadata,
                "node_id": node.node.node_id,
            }
            results.append(result)

        return results

    def get_document_by_id(self, node_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve a specific document by its node ID.

        Args:
            node_id: The node ID to retrieve

        Returns:
            Document data if found, None otherwise
        """
        if self.index is None:
            if not self.load_index():
                return None

        try:
            # Get document from docstore
            doc = self.index.docstore.get_document(node_id)

            if doc:
                return {
                    "text": doc.get_content(),
                    "metadata": doc.metadata,
                    "node_id": doc.node_id
                }
        except Exception as e:
            print(f"Error retrieving document {node_id}: {e}")

        return None

    def get_index_stats(self) -> Dict[str, Any]:
        """Get statistics about the loaded index.

        Returns:
            Dictionary with index statistics
        """
        if self.index is None:
            return {
                "loaded": False,
                "message": "No index loaded"
            }

        return {
            "loaded": True,
            "num_nodes": len(self.index.docstore.docs),
            "embedding_model": "text-embedding-3-large",
            "vector_store_path": str(self.vector_store_path)
        }
