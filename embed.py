"""Embedding + vector store for the Unofficial Guide (F-1 / OPT corpus).

Stage 2 of the pipeline: read `chunks.jsonl`, embed each chunk with
all-MiniLM-L6-v2, and load them into a persistent ChromaDB collection. Also
exposes `retrieve()` for the retrieval/generation stages to import.

Build the index:   python embed.py
Smoke-test only:    python embed.py --query "how many unemployment days do I get?"
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import chromadb
from sentence_transformers import SentenceTransformer

ROOT = Path(__file__).parent
CHUNKS_FILE = ROOT / "chunks.jsonl"
CHROMA_DIR = ROOT / "chroma_db"

MODEL_NAME = "all-MiniLM-L6-v2"
COLLECTION_NAME = "opt_guide"
TOP_K = 5

_model: SentenceTransformer | None = None


def get_model() -> SentenceTransformer:
    """Load the embedding model once and reuse it."""
    global _model
    if _model is None:
        _model = SentenceTransformer(MODEL_NAME)
    return _model


def get_collection() -> chromadb.api.models.Collection.Collection:
    """Open (or create) the persistent ChromaDB collection. Cosine space."""
    client = chromadb.PersistentClient(path=str(CHROMA_DIR))
    return client.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"},
    )


def load_chunks() -> list[dict]:
    if not CHUNKS_FILE.exists():
        raise FileNotFoundError(f"{CHUNKS_FILE.name} not found — run ingest.py first.")
    return [json.loads(line) for line in CHUNKS_FILE.open(encoding="utf-8")]


def build_index(batch_size: int = 128) -> int:
    """Embed every chunk and (re)load the ChromaDB collection from scratch."""
    chunks = load_chunks()
    print(f"Loaded {len(chunks)} chunks from {CHUNKS_FILE.name}")

    # Start clean so re-runs don't duplicate or leave stale chunks behind.
    client = chromadb.PersistentClient(path=str(CHROMA_DIR))
    try:
        client.delete_collection(COLLECTION_NAME)
    except Exception:
        pass
    collection = client.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"},
    )

    model = get_model()
    print(f"Embedding with {MODEL_NAME} (dim={model.get_sentence_embedding_dimension()}) ...")

    for start in range(0, len(chunks), batch_size):
        batch = chunks[start : start + batch_size]
        texts = [c["text"] for c in batch]
        embeddings = model.encode(
            texts, normalize_embeddings=True, show_progress_bar=False
        ).tolist()
        collection.add(
            ids=[c["id"] for c in batch],
            embeddings=embeddings,
            documents=texts,
            metadatas=[
                {
                    "source": c["source"],
                    "url": c["url"],
                    "filename": c["filename"],
                    "chunk_index": c["chunk_index"],
                }
                for c in batch
            ],
        )
        print(f"  indexed {min(start + batch_size, len(chunks))}/{len(chunks)}")

    print(f"Done. Collection '{COLLECTION_NAME}' now holds {collection.count()} chunks.")
    return collection.count()


def retrieve(query: str, k: int = TOP_K) -> list[dict]:
    """Return the top-k chunks for a query, each with source/url/distance."""
    collection = get_collection()
    query_emb = get_model().encode(
        [query], normalize_embeddings=True
    ).tolist()
    res = collection.query(
        query_embeddings=query_emb,
        n_results=k,
        include=["documents", "metadatas", "distances"],
    )
    hits = []
    for doc, meta, dist in zip(
        res["documents"][0], res["metadatas"][0], res["distances"][0]
    ):
        hits.append({**meta, "text": doc, "distance": dist})
    return hits


def _print_hits(query: str, hits: list[dict]) -> None:
    print(f"\nQ: {query}")
    for i, h in enumerate(hits, 1):
        sim = 1 - h["distance"]  # cosine distance -> similarity
        print(f"  [{i}] sim={sim:.3f}  {h['source']}")
        print(f"      {h['text'][:160].strip().replace(chr(10), ' ')} ...")


SMOKE_QUERIES = [
    "How many total days of unemployment am I allowed on OPT and STEM OPT?",
    "How many days do I have to report a change of employer?",
    "How long can I work while my STEM OPT extension is pending?",
    "Can I be self-employed on STEM OPT?",
    "Is it safe to travel while my STEM extension is pending and my EAD expired?",
]


def main() -> None:
    parser = argparse.ArgumentParser(description="Build or query the OPT vector store.")
    parser.add_argument("--query", help="Run a single retrieval query instead of building.")
    parser.add_argument("--k", type=int, default=TOP_K, help="Number of chunks to retrieve.")
    parser.add_argument(
        "--no-build", action="store_true", help="Skip building; run the smoke-test queries."
    )
    args = parser.parse_args()

    if args.query:
        _print_hits(args.query, retrieve(args.query, args.k))
        return

    if not args.no_build:
        build_index()

    print("\n=== Smoke test: top-3 retrieval for each eval question ===")
    for q in SMOKE_QUERIES:
        _print_hits(q, retrieve(q, k=3))


if __name__ == "__main__":
    main()
