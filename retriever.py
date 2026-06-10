"""Embedding, vector storage, and semantic retrieval with optional hybrid search."""

import chromadb
from chromadb.utils import embedding_functions
from rank_bm25 import BM25Okapi

from config import (
    CHROMA_DIR,
    COLLECTION_NAME,
    EMBEDDING_MODEL,
    RELEVANCE_THRESHOLD,
    TOP_K,
)
from ingest import ingest_all

_collection = None
_bm25_index = None
_bm25_chunks = None


def _get_collection():
    """Get or create the ChromaDB collection with sentence-transformers embeddings."""
    global _collection
    if _collection is not None:
        return _collection

    client = chromadb.PersistentClient(path=str(CHROMA_DIR))
    embed_fn = embedding_functions.SentenceTransformerEmbeddingFunction(
        model_name=EMBEDDING_MODEL
    )

    _collection = client.get_or_create_collection(
        name=COLLECTION_NAME,
        embedding_function=embed_fn,
        metadata={"hnsw:space": "cosine"},
    )
    return _collection


def embed_and_store(chunks: list[dict] | None = None) -> int:
    """
    Embed chunks and store in ChromaDB. Returns number of chunks stored.
    Skips if collection already has data.
    """
    global _bm25_index, _bm25_chunks

    collection = _get_collection()

    if collection.count() > 0:
        print(f"Collection already has {collection.count()} chunks — skipping ingestion.")
        _build_bm25_index_from_collection()
        return collection.count()

    if chunks is None:
        chunks = ingest_all()

    if not chunks:
        print("No chunks produced — check your documents and chunking logic.")
        return 0

    ids = [f"{c['source']}_{c['chunk_index']}" for c in chunks]
    texts = [c["text"] for c in chunks]
    metadatas = [{"source": c["source"], "chunk_index": c["chunk_index"]} for c in chunks]

    # Add in batches to avoid memory issues
    batch_size = 100
    for i in range(0, len(texts), batch_size):
        collection.add(
            ids=ids[i : i + batch_size],
            documents=texts[i : i + batch_size],
            metadatas=metadatas[i : i + batch_size],
        )

    _build_bm25_index(chunks)
    print(f"Stored {len(chunks)} chunks in ChromaDB.")
    return len(chunks)


def _build_bm25_index(chunks: list[dict]):
    """Build BM25 keyword index for hybrid search."""
    global _bm25_index, _bm25_chunks
    _bm25_chunks = chunks
    tokenized = [c["text"].lower().split() for c in chunks]
    _bm25_index = BM25Okapi(tokenized)


def _build_bm25_index_from_collection():
    """Rebuild BM25 index from existing ChromaDB data."""
    collection = _get_collection()
    results = collection.get(include=["documents", "metadatas"])
    chunks = [
        {"text": doc, "source": meta["source"], "chunk_index": meta["chunk_index"]}
        for doc, meta in zip(results["documents"], results["metadatas"])
    ]
    _build_bm25_index(chunks)


def retrieve(query: str, top_k: int = TOP_K) -> list[dict]:
    """
    Semantic search: embed query and return top-k most similar chunks.

    Returns list of dicts: {text, source, chunk_index, distance}
    """
    collection = _get_collection()

    results = collection.query(
        query_texts=[query],
        n_results=top_k,
        include=["documents", "metadatas", "distances"],
    )

    chunks = []
    for doc, meta, dist in zip(
        results["documents"][0],
        results["metadatas"][0],
        results["distances"][0],
    ):
        if dist <= RELEVANCE_THRESHOLD:
            chunks.append({
                "text": doc,
                "source": meta["source"],
                "chunk_index": meta["chunk_index"],
                "distance": dist,
            })

    return chunks


def retrieve_hybrid(query: str, top_k: int = TOP_K, alpha: float = 0.7) -> list[dict]:
    """
    Hybrid search: combine semantic (ChromaDB) and keyword (BM25) scores.

    alpha weights semantic score (0.7 = 70% semantic, 30% BM25).
    Returns top-k chunks with combined scoring.
    """
    global _bm25_index, _bm25_chunks

    collection = _get_collection()

    if _bm25_index is None:
        _build_bm25_index_from_collection()

    # Semantic results
    n_candidates = min(top_k * 3, collection.count())
    sem_results = collection.query(
        query_texts=[query],
        n_results=n_candidates,
        include=["documents", "metadatas", "distances"],
    )

    # Build lookup for semantic scores (convert distance to similarity)
    sem_scores = {}
    for doc, meta, dist in zip(
        sem_results["documents"][0],
        sem_results["metadatas"][0],
        sem_results["distances"][0],
    ):
        key = f"{meta['source']}_{meta['chunk_index']}"
        sem_scores[key] = {
            "text": doc,
            "source": meta["source"],
            "chunk_index": meta["chunk_index"],
            "distance": dist,
            "semantic_score": 1 - dist,
        }

    # BM25 scores
    tokenized_query = query.lower().split()
    bm25_scores = _bm25_index.get_scores(tokenized_query)
    max_bm25 = max(bm25_scores) if max(bm25_scores) > 0 else 1

    combined = []
    for i, chunk in enumerate(_bm25_chunks):
        key = f"{chunk['source']}_{chunk['chunk_index']}"
        bm25_norm = bm25_scores[i] / max_bm25

        if key in sem_scores:
            sem = sem_scores[key]["semantic_score"]
        else:
            sem = 0

        combined_score = alpha * sem + (1 - alpha) * bm25_norm

        entry = sem_scores.get(key, {
            "text": chunk["text"],
            "source": chunk["source"],
            "chunk_index": chunk["chunk_index"],
            "distance": 1.0,
        })
        entry["combined_score"] = combined_score
        entry["bm25_score"] = bm25_norm
        combined.append(entry)

    combined.sort(key=lambda x: x["combined_score"], reverse=True)

    return combined[:top_k]


if __name__ == "__main__":
    count = embed_and_store()
    print(f"\nTesting retrieval with {count} chunks...\n")

    test_queries = [
        "Which dining hall has better food, Lenoir or Chase?",
        "What PLUS Swipe options are available after 3 PM?",
        "Best vegan food options on campus?",
    ]

    for q in test_queries:
        print(f"Query: {q}")
        chunks = retrieve(q)
        for c in chunks:
            print(f"  [{c['source']}] (dist: {c['distance']:.3f}) {c['text'][:80]}...")
        print()
