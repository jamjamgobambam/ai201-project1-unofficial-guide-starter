"""Document ingestion: load, clean, and chunk UNC Chapel Hill dining documents."""

import re
from pathlib import Path

from config import CHUNK_OVERLAP, CHUNK_SIZE, DOCUMENTS_DIR


def load_documents(docs_dir: Path = DOCUMENTS_DIR) -> list[dict]:
    """Load all .txt documents from the documents directory."""
    documents = []
    for filepath in sorted(docs_dir.glob("*.txt")):
        text = filepath.read_text(encoding="utf-8")
        documents.append({
            "source": filepath.name,
            "text": text,
        })
    return documents


def clean_text(text: str) -> str:
    """Remove HTML artifacts, normalize whitespace, and strip boilerplate."""
    # Decode common HTML entities
    text = text.replace("&amp;", "&")
    text = text.replace("&nbsp;", " ")
    text = text.replace("&#39;", "'")
    text = text.replace("&lt;", "<")
    text = text.replace("&gt;", ">")

    # Remove HTML tags if any slipped through
    text = re.sub(r"<[^>]+>", "", text)

    # Normalize whitespace — collapse multiple spaces/newlines
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    text = text.strip()

    return text


def chunk_text(text: str, chunk_size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> list[str]:
    """
    Split text into overlapping chunks using paragraph-aware boundaries.

    Tries to break at paragraph or sentence boundaries within the sliding window
    so chunks remain self-contained thoughts rather than mid-word fragments.
    """
    if not text:
        return []

    # First split on paragraph boundaries for natural sections
    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]

    chunks = []
    current = ""

    for para in paragraphs:
        # If a single paragraph fits in one chunk, accumulate paragraphs
        if len(para) <= chunk_size:
            candidate = f"{current}\n\n{para}".strip() if current else para
            if len(candidate) <= chunk_size:
                current = candidate
            else:
                if current:
                    chunks.append(current)
                current = para
        else:
            # Paragraph too long — split with sliding window
            if current:
                chunks.append(current)
                current = ""
            chunks.extend(_sliding_window_split(para, chunk_size, overlap))

    if current:
        chunks.append(current)

    # Filter empty chunks
    return [c for c in chunks if c.strip()]


def _sliding_window_split(text: str, chunk_size: int, overlap: int) -> list[str]:
    """Split long text with overlap, preferring sentence boundaries."""
    chunks = []
    start = 0

    while start < len(text):
        end = start + chunk_size

        if end >= len(text):
            chunks.append(text[start:].strip())
            break

        # Try to break at sentence boundary within last 30% of chunk
        search_start = start + int(chunk_size * 0.7)
        best_break = -1
        for sep in [". ", ".\n", "? ", "! ", "\n"]:
            idx = text.rfind(sep, search_start, end)
            if idx > best_break:
                best_break = idx + len(sep)

        if best_break > start:
            end = best_break

        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)

        start = end - overlap if end - overlap > start else end

    return chunks


def ingest_all(docs_dir: Path = DOCUMENTS_DIR) -> list[dict]:
    """
    Full ingestion pipeline: load → clean → chunk.
    Returns list of dicts with text, source, and chunk_index metadata.
    """
    documents = load_documents(docs_dir)
    all_chunks = []

    for doc in documents:
        cleaned = clean_text(doc["text"])
        chunks = chunk_text(cleaned)

        for i, chunk in enumerate(chunks):
            all_chunks.append({
                "text": chunk,
                "source": doc["source"],
                "chunk_index": i,
            })

    return all_chunks


if __name__ == "__main__":
    chunks = ingest_all()
    print(f"Total chunks produced: {len(chunks)}")
    print("\n--- Sample chunks ---")
    for chunk in chunks[:5]:
        print(f"\n[{chunk['source']}] (chunk {chunk['chunk_index']})")
        print(chunk["text"][:200] + "...")
