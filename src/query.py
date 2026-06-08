"""
query.py — End-to-end query function.

Wires together: retrieve → generate → return structured result.
This is the single entry point used by app.py and evaluate.py.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from retrieve import retrieve
from generate import generate_answer

DEFAULT_TOP_K = 5


def ask(question: str, top_k: int = DEFAULT_TOP_K) -> dict:
    """
    Run a full RAG query: retrieve relevant chunks, then generate a
    grounded answer.

    Args:
        question: Plain-language question from the user
        top_k:    Number of chunks to retrieve (default 5)

    Returns:
        dict with:
            answer      (str)        — grounded LLM response
            sources     (list[str])  — unique source filenames cited
            chunks      (list[dict]) — retrieved chunks with distances
            question    (str)        — the original question (for logging)
    """
    # Step 1: Semantic retrieval
    retrieved = retrieve(question, top_k=top_k)

    # Step 2: Grounded generation
    result = generate_answer(question, retrieved)

    # Pass question through for logging / eval
    result["question"] = question

    return result


def ask_pretty(question: str, top_k: int = DEFAULT_TOP_K) -> str:
    """
    Convenience wrapper that returns a formatted string response.
    Useful for CLI testing.
    """
    result = ask(question, top_k=top_k)

    sources_str = "\n".join(f"  • {s}" for s in result["sources"])
    chunks_str = "\n\n".join(
        f"  [{r['rank']}] (dist={r['distance']:.3f}) {r['source']}\n"
        f"      {r['text'][:150]}..."
        for r in result["chunks"]
    )

    return (
        f"Question: {result['question']}\n\n"
        f"Answer:\n{result['answer']}\n\n"
        f"Sources:\n{sources_str}\n\n"
        f"Retrieved chunks:\n{chunks_str}"
    )


if __name__ == "__main__":
    questions = [
        "Does Professor Kosta curve grades in CS 3354?",
        "Is the textbook required for CS 4308 with Huang?",
        "What is the capital of France?",  # Out-of-scope test
    ]

    print("=" * 60)
    print("UTA Unofficial Guide — Query Test")
    print("=" * 60)

    for q in questions:
        print(f"\n{'─'*60}")
        print(ask_pretty(q))
