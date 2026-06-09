"""
build_index.py — Milestone 4
Embeds all cleaned chunks with all-MiniLM-L6-v2 and stores them in a
persistent ChromaDB collection.  Also exposes a retrieve() function used
by app.py in Milestone 5.

Usage:
    python3 build_index.py          # (re)build the index and run test queries
    from build_index import retrieve # use in app.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import chromadb
from sentence_transformers import SentenceTransformer

# ── Import the ingestion pipeline from Milestone 3 ──────────────────────────
from ingest import DOCUMENTS, extract_text_from_pdf, clean_to_markdown, chunk_text


# ── Constants ────────────────────────────────────────────────────────────────
MODEL_NAME      = "all-MiniLM-L6-v2"
COLLECTION_NAME = "columbia_cs_reviews"
DB_PATH         = "./chroma_db"
TOP_K           = 4          # default chunks returned per query
EMBED_BATCH     = 64         # how many chunks to encode in one model call


# ── Lazy singletons (model and DB client are loaded once, reused everywhere) ─
_model:      SentenceTransformer | None = None
_client:     chromadb.ClientAPI  | None = None
_collection: chromadb.Collection | None = None


def _get_model() -> SentenceTransformer:
    global _model
    if _model is None:
        print(f"[INFO] Loading embedding model: {MODEL_NAME} …")
        _model = SentenceTransformer(MODEL_NAME)
    return _model


def _get_collection(create: bool = False) -> chromadb.Collection:
    """
    Returns the persistent ChromaDB collection.
    Pass create=True only during build_index() to wipe and recreate it.
    """
    global _client, _collection

    if _client is None:
        _client = chromadb.PersistentClient(path=DB_PATH)

    if create:
        # Wipe any previous index so we always start clean
        try:
            _client.delete_collection(COLLECTION_NAME)
            print(f"[INFO] Deleted existing collection '{COLLECTION_NAME}'")
        except Exception:
            pass
        _collection = _client.create_collection(
            name=COLLECTION_NAME,
            metadata={"hnsw:space": "cosine"},   # cosine similarity → lower score = better match
        )
        print(f"[INFO] Created fresh collection '{COLLECTION_NAME}'")
    else:
        if _collection is None:
            _collection = _client.get_collection(COLLECTION_NAME)

    return _collection


# ── Step 1: Run the ingestion pipeline ───────────────────────────────────────
def run_ingestion_pipeline() -> list[dict]:
    """
    Iterates over every document in the registry, extracts raw text,
    cleans it, and splits it into chunks.
    Returns a flat list of chunk dicts (keys: text, source, chunk_index).
    """
    all_chunks: list[dict] = []

    for doc in DOCUMENTS:
        raw = extract_text_from_pdf(doc["path"])
        if not raw:
            print(f"  [SKIP] Could not extract text from: {doc['path']}")
            continue

        cleaned = clean_to_markdown(
            raw_text=raw,
            source_hint=doc.get("source_hint", ""),
            professor_name=doc.get("professor_name", ""),
            department=doc.get("department", ""),
        )

        chunks = chunk_text(cleaned, source=doc.get("source_hint", doc["path"]))
        all_chunks.extend(chunks)

    return all_chunks


# ── Step 2: Embed and load into ChromaDB ─────────────────────────────────────
def build_index() -> int:
    """
    Runs the full ingestion + embedding pipeline and persists everything to
    ./chroma_db.  Returns the total number of chunks stored.
    """
    print("\n" + "="*60)
    print("STEP 1 — Ingestion pipeline")
    print("="*60)
    chunks = run_ingestion_pipeline()
    print(f"\n  → {len(chunks)} chunks ready for embedding\n")

    if not chunks:
        print("[ERROR] No chunks produced — aborting.")
        sys.exit(1)

    print("="*60)
    print("STEP 2 — Embedding with all-MiniLM-L6-v2")
    print("="*60)
    model = _get_model()

    texts = [c["text"] for c in chunks]
    print(f"  Encoding {len(texts)} chunks in batches of {EMBED_BATCH} …")
    embeddings = model.encode(
        texts,
        batch_size=EMBED_BATCH,
        show_progress_bar=True,
        convert_to_numpy=True,
    )
    print(f"  Embedding shape: {embeddings.shape}")   # (n_chunks, 384)

    print("\n" + "="*60)
    print("STEP 3 — Loading into ChromaDB")
    print("="*60)
    collection = _get_collection(create=True)

    # Build parallel lists required by collection.add()
    ids        = [f"chunk_{i:04d}"       for i in range(len(chunks))]
    documents  = [c["text"]              for c in chunks]
    metadatas  = [
        {
            "source":      c["source"],         # human-readable document name
            "chunk_index": c["chunk_index"],    # position of this chunk within its source doc
        }
        for c in chunks
    ]
    vecs = embeddings.tolist()   # ChromaDB expects plain Python lists

    # Add in batches to stay within ChromaDB's recommended batch ceiling
    BATCH = 500
    for start in range(0, len(chunks), BATCH):
        end = start + BATCH
        collection.add(
            ids        = ids[start:end],
            embeddings = vecs[start:end],
            documents  = documents[start:end],
            metadatas  = metadatas[start:end],
        )
        print(f"  Stored chunks {start}–{min(end, len(chunks))-1}")

    total = collection.count()
    print(f"\n  ✓ ChromaDB collection '{COLLECTION_NAME}' contains {total} vectors")
    print(f"  ✓ Persisted to {Path(DB_PATH).resolve()}")
    return total


# ── Step 3: Retrieval function ────────────────────────────────────────────────
def retrieve(query: str, k: int = TOP_K) -> list[dict]:
    """
    Embeds *query* and returns the *k* closest chunks from ChromaDB.

    Each result dict contains:
        text        – the raw chunk text
        source      – human-readable document name
        chunk_index – position of the chunk within its source doc
        distance    – cosine distance (0 = identical, 2 = opposite)
                      lower is better
    """
    model      = _get_model()
    collection = _get_collection(create=False)

    query_vec = model.encode([query], convert_to_numpy=True)[0].tolist()

    results = collection.query(
        query_embeddings=[query_vec],
        n_results=k,
        include=["documents", "metadatas", "distances"],
    )

    # Unpack the nested lists ChromaDB returns (one list per query)
    docs       = results["documents"][0]
    metas      = results["metadatas"][0]
    distances  = results["distances"][0]

    return [
        {
            "text":        doc,
            "source":      meta["source"],
            "chunk_index": meta["chunk_index"],
            "distance":    round(dist, 4),
        }
        for doc, meta, dist in zip(docs, metas, distances)
    ]


# ── CLI entry-point ───────────────────────────────────────────────────────────
if __name__ == "__main__":
    # ── Build the index ──────────────────────────────────────────────────────
    build_index()

    # ── Evaluation plan test queries ─────────────────────────────────────────
    TEST_QUERIES = [
        (
            "Q1",
            "Why do students warn against taking Agile Project Management?",
            "Grading was confusing and harsh; TAs graded discussion posts with "
            "unclear standards; large portions of class scored in 60–70 range with no curve.",
        ),
        (
            "Q2",
            "What are the differences in workload and format between "
            "Tech Interview Prep and Competitive Programming?",
            "Both cover similar interview content. Competitive Programming is more "
            "algorithm-heavy with weekly contests (CodeForces). Tech Interview Prep "
            "is lighter and includes live mock-interview problem solving in class.",
        ),
        (
            "Q3",
            "What is the general consensus on Jae Woo Lee's "
            "Advanced Programming (AP) class?",
            "Students praise Lee as a clear, exceptional lecturer but call the course "
            "brutally difficult due to strict grading, unforgiving assignments, and "
            "little to no partial credit.",
        ),
    ]

    print("\n" + "="*60)
    print("RETRIEVAL TEST")
    print("="*60)

    for label, query, expected in TEST_QUERIES:
        print(f"\n{'─'*60}")
        print(f"{label}: {query}")
        print(f"Expected answer hint: {expected}")
        print(f"{'─'*60}")

        hits = retrieve(query, k=TOP_K)

        for rank, hit in enumerate(hits, start=1):
            print(f"\n  Rank {rank} | distance={hit['distance']} | "
                  f"source: {hit['source']} (chunk {hit['chunk_index']})")
            print(f"  {'·'*54}")
            # Print the chunk text, indented for readability
            for line in hit["text"].splitlines():
                print(f"    {line}")
