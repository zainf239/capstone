"""Evaluation metrics for RAG system quality assessment.

This module provides metrics to evaluate:
- Answer relevance
- Source quality
- Response times
- System performance
"""

import sys
from pathlib import Path
from typing import List, Dict, Any, Optional
import time

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))


class RAGEvaluator:
    """Evaluates RAG system performance using various metrics."""

    def __init__(self):
        """Initialize the evaluator."""
        self.results: List[Dict[str, Any]] = []

    def evaluate_answer(
        self,
        question: str,
        answer: str,
        sources: List[Dict[str, Any]],
        expected_answer: Optional[str] = None,
        response_time: Optional[float] = None
    ) -> Dict[str, Any]:
        """Evaluate a single answer.

        Args:
            question: The question asked
            answer: The generated answer
            sources: Retrieved source documents
            expected_answer: Optional expected/reference answer
            response_time: Optional response time in seconds

        Returns:
            Dictionary with evaluation metrics
        """
        metrics = {
            "question": question,
            "answer_length_chars": len(answer),
            "answer_length_words": len(answer.split()),
            "num_sources": len(sources),
            "has_answer": len(answer) > 0 and answer.strip() != "",
            "response_time": response_time
        }

        # Source quality metrics
        if sources:
            scores = [s.get("score", 0) for s in sources]
            metrics["avg_source_score"] = sum(scores) / len(scores)
            metrics["max_source_score"] = max(scores)
            metrics["min_source_score"] = min(scores)
            metrics["score_variance"] = self._calculate_variance(scores)

        # Compare with expected answer if provided
        if expected_answer:
            metrics["expected_answer"] = expected_answer
            metrics["overlap_score"] = self._calculate_word_overlap(answer, expected_answer)

        return metrics

    def _calculate_variance(self, values: List[float]) -> float:
        """Calculate variance of a list of values."""
        if not values:
            return 0.0
        mean = sum(values) / len(values)
        return sum((x - mean) ** 2 for x in values) / len(values)

    def _calculate_word_overlap(self, text1: str, text2: str) -> float:
        """Calculate word overlap between two texts.

        Returns a score between 0 and 1 representing the overlap.
        """
        words1 = set(text1.lower().split())
        words2 = set(text2.lower().split())

        if not words1 or not words2:
            return 0.0

        intersection = len(words1 & words2)
        union = len(words1 | words2)

        return intersection / union if union > 0 else 0.0

    def add_result(self, result: Dict[str, Any]) -> None:
        """Add an evaluation result to the collection.

        Args:
            result: Evaluation result dictionary
        """
        self.results.append(result)

    def get_summary_statistics(self) -> Dict[str, Any]:
        """Calculate summary statistics across all evaluations.

        Returns:
            Dictionary with aggregated metrics
        """
        if not self.results:
            return {"error": "No results to summarize"}

        # Calculate averages
        total_results = len(self.results)

        avg_answer_length = sum(r["answer_length_words"] for r in self.results) / total_results
        avg_num_sources = sum(r["num_sources"] for r in self.results) / total_results

        # Source scores
        results_with_scores = [r for r in self.results if "avg_source_score" in r]
        if results_with_scores:
            avg_source_score = sum(r["avg_source_score"] for r in results_with_scores) / len(results_with_scores)
        else:
            avg_source_score = 0.0

        # Response times
        results_with_time = [r for r in self.results if r.get("response_time") is not None]
        if results_with_time:
            avg_response_time = sum(r["response_time"] for r in results_with_time) / len(results_with_time)
            min_response_time = min(r["response_time"] for r in results_with_time)
            max_response_time = max(r["response_time"] for r in results_with_time)
        else:
            avg_response_time = None
            min_response_time = None
            max_response_time = None

        # Overlap scores (if available)
        results_with_overlap = [r for r in self.results if "overlap_score" in r]
        if results_with_overlap:
            avg_overlap = sum(r["overlap_score"] for r in results_with_overlap) / len(results_with_overlap)
        else:
            avg_overlap = None

        # Success rate
        successful_answers = sum(1 for r in self.results if r.get("has_answer", False))
        success_rate = successful_answers / total_results

        return {
            "total_evaluations": total_results,
            "success_rate": success_rate,
            "avg_answer_length_words": avg_answer_length,
            "avg_num_sources": avg_num_sources,
            "avg_source_score": avg_source_score,
            "avg_response_time": avg_response_time,
            "min_response_time": min_response_time,
            "max_response_time": max_response_time,
            "avg_overlap_score": avg_overlap
        }

    def print_summary(self) -> None:
        """Print a formatted summary of evaluation results."""
        stats = self.get_summary_statistics()

        print("\n" + "="*80)
        print("RAG SYSTEM EVALUATION SUMMARY")
        print("="*80)

        print(f"\nTotal Evaluations: {stats['total_evaluations']}")
        print(f"Success Rate: {stats['success_rate']:.1%}")

        print(f"\nAnswer Quality:")
        print(f"  Average Answer Length: {stats['avg_answer_length_words']:.1f} words")
        print(f"  Average Sources Used: {stats['avg_num_sources']:.1f}")
        print(f"  Average Source Score: {stats['avg_source_score']:.3f}")

        if stats['avg_overlap_score'] is not None:
            print(f"  Average Overlap with Expected: {stats['avg_overlap_score']:.3f}")

        if stats['avg_response_time'] is not None:
            print(f"\nPerformance:")
            print(f"  Average Response Time: {stats['avg_response_time']:.2f}s")
            print(f"  Min Response Time: {stats['min_response_time']:.2f}s")
            print(f"  Max Response Time: {stats['max_response_time']:.2f}s")

        print("="*80 + "\n")

    def export_results(self) -> List[Dict[str, Any]]:
        """Export all evaluation results.

        Returns:
            List of result dictionaries
        """
        return self.results.copy()
