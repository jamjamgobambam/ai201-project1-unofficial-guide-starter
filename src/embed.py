"""
embed.py — Embedding and vector store management.

Embeds chunks using all-MiniLM-L6-v2 (local, no API key required)
and stores them in a persistent ChromaDB collection with source metadata.

Usage:
  python src/embed.py          # Build/rebuild the vector store
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

# Allow running from project root or src/
sys.path.insert(0, str(Path(__file__).parent))

import chromadb
from sentence_transformers import SentenceTransformer

from ingest import load_documents
from chunker import chunk_documents


# ── Configuration ─────────────────────────────────────────────────────────────

EMBEDDING_MODEL = "all-MiniLM-L6-v2"
COLLECTION_NAME = "uta_unofficial_guide"
CHROMA_DIR = Path(__file__).parent.parent / "chroma_db"

# Embedding batch size — process in batches to show progress
BATCH_SIZE = 32


# ── Module-level singletons (lazy-loaded) ────────────────────────────────────

_model: SentenceTransformer | None = None
_client: chromadb.PersistentClient | None = None
_collection = None


def get_model() -> SentenceTransformer:
    """Load the embedding model once and cache it."""
    global _model
    if _model is None:
        print(f"Loading embedding model: {EMBEDDING_MODEL} ...")
        _model = SentenceTransformer(EMBEDDING_MODEL)
        print("Model loaded.")
    return _model


def get_collection(reset: bool = False):
    """
    Return the ChromaDB collection, creating it if needed.
    Set reset=True to wipe and rebuild the store.
    """
    global _client, _collection

    CHROMA_DIR.mkdir(parents=True, exist_ok=True)

    if _client is None:
        _client = chromadb.PersistentClient(path=str(CHROMA_DIR))

    if reset:
        try:
            _client.delete_collection(COLLECTION_NAME)
            print(f"Deleted existing collection: {COLLECTION_NAME}")
        except Exception:
            pass
        _collection = None

    if _collection is None:
        _collection = _client.get_or_create_collection(
            name=COLLECTION_NAME,
            metadata={"hnsw:space": "cosine"},  # cosine similarity
        )

    return _collection


def embed_and_store(chunks: list[dict], reset: bool = True) -> None:
    """
    Embed all chunks and upsert them into ChromaDB.

    Each chunk is stored with:
        id        — chunk_id (e.g. "rmp_kosta_cs3354.txt::chunk_0")
        embedding — 384-dim float vector from all-MiniLM-L6-v2
        document  — the chunk text (ChromaDB 'documents' field)
        metadata  — {source, chunk_id, char_start}

    Args:
        chunks: list of chunk dicts from chunk.chunk_documents()
        reset:  if True, wipe the collection before inserting
    """
    if not chunks:
        print("No chunks to embed.")
        return

    model = get_model()
    collection = get_collection(reset=reset)

    total = len(chunks)
    print(f"\nEmbedding {total} chunks in batches of {BATCH_SIZE}...")

    for batch_start in range(0, total, BATCH_SIZE):
        batch = chunks[batch_start: batch_start + BATCH_SIZE]

        texts = [c["text"] for c in batch]
        ids = [c["chunk_id"] for c in batch]
        metadatas = [
            {
                "source": c["source"],
                "chunk_id": c["chunk_id"],
                "char_start": c.get("char_start", 0),
            }
            for c in batch
        ]

        # Encode — returns numpy array of shape (batch_size, 384)
        embeddings = model.encode(texts, show_progress_bar=False)

        collection.upsert(
            ids=ids,
            embeddings=embeddings.tolist(),
            documents=texts,
            metadatas=metadatas,
        )

        batch_end = min(batch_start + BATCH_SIZE, total)
        print(f"  Stored chunks {batch_start + 1}–{batch_end} / {total}")

    count = collection.count()
    print(f"\nVector store ready: {count} chunks in '{COLLECTION_NAME}'")
    print(f"Stored at: {CHROMA_DIR}")


def collection_count() -> int:
    """Return the number of chunks currently in the collection."""
    return get_collection().count()


if __name__ == "__main__":
    print("=" * 60)
    print("UTA Unofficial Guide — Build Vector Store")
    print("=" * 60)

    print("\nStep 1: Load documents")
    docs = load_documents()

    if not docs:
        print("No documents found. Add .txt or .pdf files to data/raw/")
        sys.exit(1)

    print("\nStep 2: Chunk documents")
    chunks = chunk_documents(docs)

    print("\nStep 3: Embed + store")
    embed_and_store(chunks, reset=True)

    print("\nDone. Run app.py to start the query interface.")
