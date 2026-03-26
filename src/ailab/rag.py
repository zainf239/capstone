"""RAG (Retrieval-Augmented Generation) module for answer synthesis.

This module handles:
- Retrieving relevant documents for a query
- Constructing an augmented prompt with context
- Generating answers using Azure OpenAI GPT-4o
- Returning synthesized answers with sources
"""

import sys
from pathlib import Path
from typing import List, Dict, Any, Optional

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from llama_index.core import Settings
from llama_index.core.llms import ChatMessage

from llamaindex_models import get_chat_model
from ailab.retrieval import WikipediaRetrieval
from config import TOP_K_RETRIEVAL, TEMPERATURE, MAX_TOKENS


class WikipediaRAG:
    """Handles retrieval-augmented generation for Wikipedia queries."""

    def __init__(self):
        """Initialize the RAG system."""
        self.retrieval = WikipediaRetrieval()
        self.llm = get_chat_model("gpt-4o")
        self.temperature = TEMPERATURE
        self.max_tokens = MAX_TOKENS

    def generate_answer(
        self,
        query: str,
        top_k: Optional[int] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None
    ) -> Dict[str, Any]:
        """Generate an answer using retrieval-augmented generation.

        Args:
            query: The user's question
            top_k: Number of documents to retrieve (defaults to config)
            temperature: LLM temperature (defaults to config)
            max_tokens: Max tokens for response (defaults to config)

        Returns:
            Dictionary with answer, sources, and metadata
        """
        # Use provided values or defaults
        k = top_k if top_k is not None else TOP_K_RETRIEVAL
        temp = temperature if temperature is not None else self.temperature
        max_tok = max_tokens if max_tokens is not None else self.max_tokens

        # Step 1: Retrieve relevant documents
        try:
            retrieved_docs = self.retrieval.query(query_text=query, top_k=k)
        except Exception as e:
            raise RuntimeError(f"Retrieval failed: {str(e)}")

        if not retrieved_docs:
            return {
                "answer": "I couldn't find any relevant information to answer your question.",
                "query": query,
                "num_sources": 0,
                "sources": [],
                "metadata": {
                    "retrieval_successful": False,
                    "generation_successful": False
                }
            }

        # Step 2: Construct augmented prompt
        prompt = self._construct_prompt(query, retrieved_docs)

        # Step 3: Generate answer with LLM
        try:
            messages = [
                ChatMessage(role="system", content="You are a helpful assistant that answers questions based on the provided context from Wikipedia articles. Use only the information from the context to answer. If the context doesn't contain enough information, say so."),
                ChatMessage(role="user", content=prompt)
            ]

            response = self.llm.chat(
                messages=messages,
                temperature=temp,
                max_tokens=max_tok
            )

            answer_text = response.message.content

        except Exception as e:
            raise RuntimeError(f"Answer generation failed: {str(e)}")

        # Step 4: Format response with sources
        sources = [
            {
                "text": doc["text"],
                "score": doc["score"],
                "metadata": doc["metadata"],
                "node_id": doc["node_id"]
            }
            for doc in retrieved_docs
        ]

        return {
            "answer": answer_text,
            "query": query,
            "num_sources": len(sources),
            "sources": sources,
            "metadata": {
                "retrieval_successful": True,
                "generation_successful": True,
                "num_retrieved": len(retrieved_docs),
                "temperature": temp,
                "max_tokens": max_tok,
                "model": "gpt-4o"
            }
        }

    def _construct_prompt(self, query: str, documents: List[Dict[str, Any]]) -> str:
        """Construct an augmented prompt with query and context.

        Args:
            query: The user's question
            documents: Retrieved documents with text and metadata

        Returns:
            Formatted prompt string
        """
        # Build context from retrieved documents
        context_parts = []
        for i, doc in enumerate(documents, 1):
            context_parts.append(f"[Document {i}]")
            context_parts.append(doc["text"])
            context_parts.append("")  # Empty line between documents

        context = "\n".join(context_parts)

        # Construct final prompt
        prompt = f"""Context from Wikipedia:

{context}

Question: {query}

Please answer the question based on the context provided above. If the context doesn't contain enough information to fully answer the question, please indicate that."""

        return prompt

    def check_ready(self) -> Dict[str, Any]:
        """Check if RAG system is ready to generate answers.

        Returns:
            Dictionary with ready status
        """
        retrieval_ready = self.retrieval.index_exists()
        llm_ready = self.llm is not None

        return {
            "ready": retrieval_ready and llm_ready,
            "retrieval_ready": retrieval_ready,
            "llm_ready": llm_ready,
            "message": "RAG system ready" if (retrieval_ready and llm_ready) else "System not ready"
        }
