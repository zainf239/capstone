"""Utility for loading test questions from HuggingFace dataset."""

import sys
from pathlib import Path
from typing import List, Dict, Any
import pandas as pd
from datasets import load_dataset

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from config import TEST_QUESTIONS_URL


def load_test_questions() -> pd.DataFrame:
    """Load test questions from HuggingFace dataset.

    Returns:
        DataFrame with test questions and expected answers
    """
    print(f"Loading test questions from: {TEST_QUESTIONS_URL}")

    # Load dataset from HuggingFace
    dataset = load_dataset("parquet", data_files=TEST_QUESTIONS_URL)

    # Convert to pandas DataFrame
    df = dataset["train"].to_pandas()

    print(f"Loaded {len(df)} test questions")
    return df


def get_sample_questions(n: int = 5) -> List[Dict[str, Any]]:
    """Get a sample of test questions.

    Args:
        n: Number of questions to return

    Returns:
        List of question dictionaries
    """
    df = load_test_questions()

    # Take first n questions
    sample_df = df.head(n)

    # Convert to list of dicts
    questions = []
    for _, row in sample_df.iterrows():
        questions.append({
            "question": row.get("question", row.get("query", "")),
            "expected_answer": row.get("answer", row.get("expected", None)),
            **{k: v for k, v in row.items() if k not in ["question", "query", "answer", "expected"]}
        })

    return questions


if __name__ == "__main__":
    # Test loading
    questions = get_sample_questions(3)
    for i, q in enumerate(questions, 1):
        print(f"\n=== Question {i} ===")
        print(f"Q: {q['question']}")
        if q.get('expected_answer'):
            print(f"A: {q['expected_answer']}")
