"""Ingestion + chunking for the Unofficial Guide (F-1 / OPT corpus).

Stage 1 of the pipeline: read the plain-text documents in `documents/`, parse the
`SOURCE:`/`URL:` provenance header off each file, split the body into overlapping
chunks, and write them to `chunks.jsonl` for the embedding stage to consume.

Run:  python ingest.py
"""

from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path

DOCUMENTS_DIR = Path(__file__).parent / "documents"
OUTPUT_FILE = Path(__file__).parent / "chunks.jsonl"

# Sized for all-MiniLM-L6-v2, which truncates at 256 tokens (~1000 chars).
# 800 chars ≈ 180-200 tokens leaves margin so no chunk is silently cut off.
CHUNK_SIZE = 800
CHUNK_OVERLAP = 150
MIN_CHUNK_CHARS = 50  # drop overlap-tail / nav fragments too small to carry meaning

HEADER_SEP = "=" * 70


@dataclass
class Document:
    filename: str
    source: str
    url: str
    text: str


@dataclass
class Chunk:
    id: str
    filename: str
    source: str
    url: str
    chunk_index: int
    text: str


def load_documents(docs_dir: Path = DOCUMENTS_DIR) -> list[Document]:
    """Read every .txt file and peel the provenance header into metadata."""
    documents: list[Document] = []
    for path in sorted(docs_dir.glob("*.txt")):
        raw = path.read_text(encoding="utf-8")
        source, url, body = _parse_header(raw)
        body = _clean_body(body)
        if not body:
            print(f"  skipped (empty after cleaning): {path.name}")
            continue
        documents.append(Document(path.name, source, url, body))
    return documents


def _parse_header(raw: str) -> tuple[str, str, str]:
    """Split a file into (source, url, body) using the SOURCE:/URL:/==== header."""
    source, url = "", ""
    if HEADER_SEP in raw:
        header, body = raw.split(HEADER_SEP, 1)
    else:
        header, body = "", raw
    for line in header.splitlines():
        if line.startswith("SOURCE:"):
            source = line[len("SOURCE:"):].strip()
        elif line.startswith("URL:"):
            url = line[len("URL:"):].strip()
    return source, url, body.strip()


def _clean_body(text: str) -> str:
    """Light preprocessing: drop one-word nav lines and collapse blank runs.

    The HTML-to-text step kept some site navigation (short menu labels on their own
    line). Dropping lines that are a single short token removes most of that noise
    without touching real sentences.
    """
    kept: list[str] = []
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped:
            kept.append("")
            continue
        # Drop bare nav labels: 1-2 word lines with no sentence punctuation.
        words = stripped.split()
        if len(words) <= 2 and not re.search(r"[.!?:;]", stripped) and len(stripped) < 25:
            continue
        kept.append(stripped)
    collapsed = re.sub(r"\n{3,}", "\n\n", "\n".join(kept))
    return collapsed.strip()


def chunk_text(text: str, size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> list[str]:
    """Paragraph-aware greedy packing with character overlap between chunks.

    Splits on blank lines first so semantic units (a forum post, an FAQ answer) stay
    together when they fit; any single paragraph longer than `size` is hard-split.
    """
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    chunks: list[str] = []
    current = ""

    def flush() -> None:
        nonlocal current
        if current.strip():
            chunks.append(current.strip())
        current = ""

    for para in paragraphs:
        # Hard-split paragraphs that exceed the chunk size on their own.
        if len(para) > size:
            flush()
            for piece in _hard_split(para, size, overlap):
                chunks.append(piece)
            continue
        if len(current) + len(para) + 2 <= size:
            current = f"{current}\n\n{para}" if current else para
        else:
            flush()
            tail = chunks[-1][-overlap:] if chunks else ""
            current = f"{tail}\n\n{para}" if tail else para
    flush()
    return chunks


def _hard_split(text: str, size: int, overlap: int) -> list[str]:
    """Fixed-window split with overlap for a single oversized paragraph."""
    pieces: list[str] = []
    start = 0
    step = max(size - overlap, 1)
    while start < len(text):
        pieces.append(text[start : start + size].strip())
        start += step
    return [p for p in pieces if p]


def build_chunks(documents: list[Document]) -> list[Chunk]:
    chunks: list[Chunk] = []
    for doc in documents:
        pieces = [p for p in chunk_text(doc.text) if len(p) >= MIN_CHUNK_CHARS]
        for i, piece in enumerate(pieces):
            stem = doc.filename.removesuffix(".txt")
            chunks.append(
                Chunk(
                    id=f"{stem}__{i:03d}",
                    filename=doc.filename,
                    source=doc.source,
                    url=doc.url,
                    chunk_index=i,
                    text=piece,
                )
            )
    return chunks


def main() -> None:
    print(f"Loading documents from {DOCUMENTS_DIR} ...")
    documents = load_documents()
    print(f"  loaded {len(documents)} documents")

    chunks = build_chunks(documents)
    with OUTPUT_FILE.open("w", encoding="utf-8") as fh:
        for chunk in chunks:
            fh.write(json.dumps(asdict(chunk), ensure_ascii=False) + "\n")

    sizes = [len(c.text) for c in chunks]
    print(f"  wrote {len(chunks)} chunks -> {OUTPUT_FILE.name}")
    if sizes:
        print(
            f"  chunk size chars: min={min(sizes)} "
            f"avg={sum(sizes) // len(sizes)} max={max(sizes)}"
        )
        per_doc = len(chunks) / len(documents)
        print(f"  avg chunks/document: {per_doc:.1f}")


if __name__ == "__main__":
    main()
