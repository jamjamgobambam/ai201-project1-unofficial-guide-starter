"""
retrieve.py — Semantic retrieval from the ChromaDB vector store.

Given a user query, embeds it and returns the top-k most similar chunks
along with their source documents and similarity distances.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from embed import get_model, get_collection

# Default number of chunks to retrieve per query
DEFAULT_TOP_K = 5


def retrieve(query: str, top_k: int = DEFAULT_TOP_K) -> list[dict]:
    """
    Retrieve the top-k most relevant chunks for a query.

    Steps:
      1. Embed the query with all-MiniLM-L6-v2 (same model as stored chunks)
      2. Run cosine similarity search in ChromaDB
      3. Return results sorted by relevance (lowest distance = most similar)

    Args:
        query:  Plain-language question from the user
        top_k:  Number of chunks to return (default 5)

    Returns:
        List of result dicts, each containing:
            text      (str)   — chunk text
            source    (str)   — source filename
            chunk_id  (str)   — unique chunk identifier
            distance  (float) — cosine distance (0 = identical, 1 = unrelated)
            rank      (int)   — rank in result list (1 = most relevant)
    """
    collection = get_collection()

    n_stored = collection.count()
    if n_stored == 0:
        raise RuntimeError(
            "Vector store is empty. Run: python src/embed.py"
        )

    # Clamp top_k to what's actually stored
    actual_k = min(top_k, n_stored)

    model = get_model()
    query_embedding = model.encode([query])[0].tolist()

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=actual_k,
        include=["documents", "metadatas", "distances"],
    )

    # Unpack ChromaDB results (nested lists — one list per query)
    docs = results["documents"][0]
    metas = results["metadatas"][0]
    distances = results["distances"][0]

    retrieved = []
    for rank, (text, meta, dist) in enumerate(
        zip(docs, metas, distances), start=1
    ):
        retrieved.append({
            "text": text,
            "source": meta.get("source", "unknown"),
            "chunk_id": meta.get("chunk_id", ""),
            "distance": round(dist, 4),
            "rank": rank,
        })

    return retrieved


def format_retrieved(results: list[dict]) -> str:
    """
    Format retrieved chunks as a human-readable string for debugging.
    Not used in the main pipeline — useful for inspect/test scripts.
    """
    lines = []
    for r in results:
        lines.append(
            f"[Rank {r['rank']} | dist={r['distance']:.3f} | {r['source']}]\n"
            f"{r['text']}\n"
        )
    return "\n".join(lines)


if __name__ == "__main__":
    test_queries = [
        "Does Professor Kosta curve grades in CS 3354?",
        "Is the textbook required for CS 4308 with Huang?",
        "How hard are the exams in Math 2425 with Tariq?",
    ]

    print("=" * 60)
    print("Retrieval Test — UTA Unofficial Guide")
    print("=" * 60)

    for query in test_queries:
        print(f"\nQuery: {query}")
        print("-" * 50)
        results = retrieve(query, top_k=3)
        for r in results:
            print(
                f"  Rank {r['rank']} | dist={r['distance']:.3f} | {r['source']}"
            )
            print(f"  {r['text'][:200]}...")
            print()
