"""End-to-end query pipeline: retrieve → generate."""

from generator import generate_response
from retriever import retrieve, retrieve_hybrid


def ask(question: str, use_hybrid: bool = False) -> dict:
    """
    Full RAG pipeline for a user question.

    Returns:
        {
            "answer": str,
            "sources": list[str],
            "chunks": list[dict],
        }
    """
    if use_hybrid:
        chunks = retrieve_hybrid(question)
    else:
        chunks = retrieve(question)

    if not chunks:
        return {
            "answer": "I don't have enough information in my sources to answer that question.",
            "sources": [],
            "chunks": [],
        }

    answer = generate_response(question, chunks)
    sources = list(dict.fromkeys(c["source"] for c in chunks))  # unique, preserve order

    return {
        "answer": answer,
        "sources": sources,
        "chunks": chunks,
    }
