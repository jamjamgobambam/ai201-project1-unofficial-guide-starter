"""
ingest.py — Document loading and cleaning pipeline.

Loads .txt and .pdf files from data/raw/, strips non-content artifacts,
and returns a list of dicts: {text, source, filepath}.
"""

import os
import re
from pathlib import Path

# Optional PDF support — graceful fallback if pdfplumber not installed
try:
    import pdfplumber
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False


RAW_DIR = Path(__file__).parent.parent / "data" / "raw"


def clean_text(text: str) -> str:
    """
    Strip artifacts that don't belong to the document's core content:
    - HTML tags and entities
    - Repeated whitespace / blank lines
    - Zero-width characters
    - Cookie/nav boilerplate patterns (navigation, share buttons, etc.)
    Returns cleaned plain text.
    """
    # Remove HTML tags
    text = re.sub(r"<[^>]+>", " ", text)

    # Decode common HTML entities
    html_entities = {
        "&amp;": "&", "&lt;": "<", "&gt;": ">",
        "&nbsp;": " ", "&quot;": '"', "&#39;": "'",
        "&apos;": "'", "&mdash;": "—", "&ndash;": "-",
    }
    for entity, replacement in html_entities.items():
        text = text.replace(entity, replacement)

    # Remove zero-width / invisible characters
    text = re.sub(r"[​‌‍﻿]", "", text)

    # Remove common web nav boilerplate
    boilerplate_patterns = [
        r"(?i)(cookie|accept all|privacy policy|terms of service|subscribe|share this|click here|read more|back to top)",
        r"(?i)(navigation|skip to content|menu|footer|header|sidebar)",
        r"(?i)(loading\.\.\.|please wait|javascript required)",
    ]
    for pattern in boilerplate_patterns:
        text = re.sub(pattern, "", text)

    # Normalize whitespace: collapse multiple spaces and blank lines
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    text = text.strip()

    return text


def load_txt(filepath: Path) -> str:
    """Load a plain text file, returning its content."""
    with open(filepath, "r", encoding="utf-8", errors="replace") as f:
        return f.read()


def load_pdf(filepath: Path) -> str:
    """
    Extract text from a digitally-created PDF using pdfplumber.
    Note: does NOT perform OCR — scanned image-only PDFs return empty text.
    """
    if not PDF_AVAILABLE:
        raise ImportError(
            "pdfplumber is not installed. Run: pip install pdfplumber"
        )
    with pdfplumber.open(filepath) as pdf:
        pages = [
            page.extract_text()
            for page in pdf.pages
            if page.extract_text()
        ]
    return "\n\n".join(pages)


def load_documents(data_dir: Path = RAW_DIR) -> list[dict]:
    """
    Walk data_dir, load all .txt and .pdf files, clean them,
    and return a list of document dicts.

    Each dict has:
        text     (str)  — cleaned document text
        source   (str)  — filename without path (used for attribution)
        filepath (str)  — absolute path string
    """
    if not data_dir.exists():
        raise FileNotFoundError(
            f"Data directory not found: {data_dir}\n"
            "Create it and add .txt or .pdf files."
        )

    documents = []
    supported = {".txt", ".pdf"}

    for filepath in sorted(data_dir.rglob("*")):
        if filepath.suffix.lower() not in supported:
            continue
        if not filepath.is_file():
            continue

        print(f"  Loading: {filepath.name} ...", end=" ")

        try:
            if filepath.suffix.lower() == ".txt":
                raw_text = load_txt(filepath)
            else:
                raw_text = load_pdf(filepath)

            cleaned = clean_text(raw_text)

            if not cleaned:
                print("SKIPPED (empty after cleaning)")
                continue

            documents.append({
                "text": cleaned,
                "source": filepath.name,
                "filepath": str(filepath),
            })
            print(f"OK ({len(cleaned):,} chars)")

        except Exception as e:
            print(f"ERROR — {e}")

    print(f"\nLoaded {len(documents)} document(s) from {data_dir}")
    return documents


if __name__ == "__main__":
    docs = load_documents()
    for doc in docs:
        print(f"\n{'='*60}")
        print(f"Source: {doc['source']}")
        print(f"Length: {len(doc['text']):,} chars")
        print(f"Preview:\n{doc['text'][:300]}...")
