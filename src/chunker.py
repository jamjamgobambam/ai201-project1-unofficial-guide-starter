"""
chunk.py — Sentence-aware sliding window chunker.

Strategy (from planning.md):
  - Chunk size:  ~400 characters
  - Overlap:      ~80 characters
  - Method:       Sentence-aware sliding window
  - Rationale:    Reviews avg 150-300 chars; 400-char windows capture 1-2
                  complete opinions without merging unrelated professors.
                  80-char overlap prevents boundary-straddling sentences
                  from becoming retrieval orphans.
"""

import re
from typing import Optional


# Target window size and overlap in characters
CHUNK_SIZE = 400
CHUNK_OVERLAP = 80
MIN_CHUNK_LENGTH = 50  # Discard fragments shorter than this


def split_into_sentences(text: str) -> list[str]:
    """
    Split text into sentences using a simple regex-based splitter.
    Falls back gracefully if nltk is unavailable.
    Handles common abbreviations to avoid false splits (Dr., Prof., etc.).
    """
    # Protect known abbreviations from being split
    abbreviations = [
        r"Dr\.", r"Prof\.", r"Mr\.", r"Ms\.", r"Mrs\.", r"Sr\.", r"Jr\.",
        r"vs\.", r"etc\.", r"e\.g\.", r"i\.e\.", r"approx\.",
    ]
    placeholder_map = {}
    protected = text
    for i, abbr in enumerate(abbreviations):
        placeholder = f"__ABBR{i}__"
        protected = re.sub(abbr, lambda m, p=placeholder: p, protected)
        # Store the original abbreviation for restoration
        placeholder_map[f"__ABBR{i}__"] = abbr.replace("\\", "")

    # Split on sentence-ending punctuation followed by whitespace + uppercase
    # Handles: ". ", "! ", "? " followed by a capital letter or newline
    sentence_endings = re.compile(r'(?<=[.!?])\s+(?=[A-Z\n])')
    raw_sentences = sentence_endings.split(protected)

    # Also split on newlines that look like review separators
    sentences = []
    for s in raw_sentences:
        # Split further on double newlines (review separators in our docs)
        parts = re.split(r'\n{2,}', s)
        sentences.extend(p.strip() for p in parts if p.strip())

    # Restore abbreviations
    restored = []
    for sentence in sentences:
        for placeholder, original in placeholder_map.items():
            sentence = sentence.replace(placeholder, original)
        if sentence.strip():
            restored.append(sentence.strip())

    return restored


def chunk_document(
    text: str,
    source: str,
    chunk_size: int = CHUNK_SIZE,
    chunk_overlap: int = CHUNK_OVERLAP,
    min_length: int = MIN_CHUNK_LENGTH,
) -> list[dict]:
    """
    Split a document into overlapping chunks using sentence-aware windows.

    Algorithm:
    1. Split text into sentences.
    2. Greedily fill a window up to chunk_size characters.
    3. When window is full, emit the chunk.
    4. Step back chunk_overlap characters to start the next window.
    5. Repeat until all sentences are consumed.

    Each chunk dict has:
        text     (str)  — the chunk text
        source   (str)  — source filename for attribution
        chunk_id (str)  — unique ID: "{source}::chunk_{n}"
        char_start (int) — approximate character offset in original doc
    """
    sentences = split_into_sentences(text)
    if not sentences:
        return []

    chunks = []
    current_window = []
    current_len = 0
    chunk_index = 0

    # Track approximate character position
    char_pos = 0

    for sentence in sentences:
        sentence_len = len(sentence)

        # If adding this sentence would exceed chunk_size AND we already
        # have content, emit the current window first
        if current_len + sentence_len > chunk_size and current_window:
            chunk_text = " ".join(current_window).strip()

            if len(chunk_text) >= min_length:
                chunks.append({
                    "text": chunk_text,
                    "source": source,
                    "chunk_id": f"{source}::chunk_{chunk_index}",
                    "char_start": max(0, char_pos - current_len),
                })
                chunk_index += 1

            # Build overlap: keep the tail of the current window
            # that fits within chunk_overlap characters
            overlap_text = ""
            overlap_sentences = []
            for s in reversed(current_window):
                if len(overlap_text) + len(s) <= chunk_overlap:
                    overlap_sentences.insert(0, s)
                    overlap_text = " ".join(overlap_sentences)
                else:
                    break

            current_window = overlap_sentences
            current_len = len(overlap_text)

        current_window.append(sentence)
        current_len += sentence_len + 1  # +1 for space
        char_pos += sentence_len + 1

    # Emit the final window if it has content
    if current_window:
        chunk_text = " ".join(current_window).strip()
        if len(chunk_text) >= min_length:
            chunks.append({
                "text": chunk_text,
                "source": source,
                "chunk_id": f"{source}::chunk_{chunk_index}",
                "char_start": max(0, char_pos - current_len),
            })

    return chunks


def chunk_documents(
    documents: list[dict],
    chunk_size: int = CHUNK_SIZE,
    chunk_overlap: int = CHUNK_OVERLAP,
) -> list[dict]:
    """
    Chunk a list of document dicts (from ingest.load_documents).
    Returns a flat list of all chunks across all documents.
    """
    all_chunks = []
    for doc in documents:
        doc_chunks = chunk_document(
            text=doc["text"],
            source=doc["source"],
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
        )
        all_chunks.extend(doc_chunks)
        print(f"  {doc['source']}: {len(doc_chunks)} chunks")

    print(f"\nTotal chunks: {len(all_chunks)}")
    return all_chunks


if __name__ == "__main__":
    from ingest import load_documents

    print("Loading documents...")
    docs = load_documents()

    print("\nChunking documents...")
    chunks = chunk_documents(docs)

    # Inspect 5 representative chunks
    print("\n" + "="*60)
    print("SAMPLE CHUNKS (5 random)")
    print("="*60)

    import random
    sample = random.sample(chunks, min(5, len(chunks)))
    for i, chunk in enumerate(sample, 1):
        print(f"\n--- Chunk {i} ---")
        print(f"Source:  {chunk['source']}")
        print(f"ID:      {chunk['chunk_id']}")
        print(f"Length:  {len(chunk['text'])} chars")
        print(f"Text:\n{chunk['text']}")
        print()

    # Size distribution summary
    lengths = [len(c["text"]) for c in chunks]
    print(f"\nChunk size stats:")
    print(f"  Min:    {min(lengths)} chars")
    print(f"  Max:    {max(lengths)} chars")
    print(f"  Mean:   {sum(lengths)//len(lengths)} chars")
    print(f"  Target: {CHUNK_SIZE} chars")
