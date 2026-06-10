"""Grounded generation for the Unofficial Guide (F-1 / OPT corpus).

Stage 3 (final) of the pipeline: take a user question, retrieve the top-k chunks
from ChromaDB, and ask Groq to answer *only* from those chunks with inline source
citations. Refuses to answer when retrieval surfaces nothing relevant.

Interactive:   python generate.py
One-shot:      python generate.py "how many unemployment days do I get on OPT?"
"""

from __future__ import annotations

import os
import sys

from dotenv import load_dotenv
from groq import Groq

from embed import retrieve, TOP_K

load_dotenv()

MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
# Cosine similarity floor — chunks below this are treated as irrelevant and dropped
# so the model isn't handed off-topic context to anchor on.
MIN_SIMILARITY = 0.25

SYSTEM_PROMPT = """You are an assistant for international students navigating F-1 \
work authorization (OPT, STEM OPT, and the H-1B cap-gap). You answer ONLY using the \
numbered SOURCES provided in the user message.

Rules:
1. Use ONLY facts stated in the SOURCES. Do not add knowledge from anywhere else.
2. After each claim, cite the source number(s) it came from, like [1] or [2][3].
3. If the SOURCES do not contain the answer, reply exactly: "I don't have enough \
information in the provided sources to answer that." Do not guess.
4. Immigration rules change and vary by case. When relevant, remind the reader to \
confirm with their school's international student office (DSO).
5. Be concise and specific. Prefer exact numbers and timeframes from the sources."""


def build_context(hits: list[dict]) -> str:
    """Render retrieved chunks as a numbered SOURCES block for the prompt."""
    blocks = []
    for i, h in enumerate(hits, 1):
        blocks.append(f"[{i}] {h['source']}\nURL: {h['url']}\n{h['text']}")
    return "\n\n".join(blocks)


def answer(question: str, k: int = TOP_K, verbose: bool = True) -> dict:
    """Return {"answer": str, "sources": list[str]} for a question.

    `sources` is empty when no retrieved chunk clears the similarity floor.
    """
    hits = [h for h in retrieve(question, k) if (1 - h["distance"]) >= MIN_SIMILARITY]

    if not hits:
        msg = "I don't have enough information in the provided sources to answer that."
        if verbose:
            print(f"\n{msg}\n(No chunk cleared the {MIN_SIMILARITY} similarity floor.)")
        return {"answer": msg, "sources": []}

    context = build_context(hits)
    user_msg = (
        f"SOURCES:\n{context}\n\n"
        f"QUESTION: {question}\n\n"
        "Answer using only the sources above, citing source numbers."
    )

    client = Groq(api_key=os.environ["GROQ_API_KEY"])
    completion = client.chat.completions.create(
        model=MODEL,
        temperature=0.1,  # low — this is fact retrieval, not creative writing
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_msg},
        ],
    )
    reply = completion.choices[0].message.content.strip()

    sources = []
    for i, h in enumerate(hits, 1):
        sim = 1 - h["distance"]
        sources.append(f"[{i}] ({sim:.2f}) {h['source']} — {h['url']}")

    if verbose:
        print(f"\n{reply}\n")
        print("Sources used:")
        for s in sources:
            print(f"  {s}")
    return {"answer": reply, "sources": sources}


def repl() -> None:
    print("Unofficial Guide — F-1 / OPT Q&A.  Ctrl-C or 'quit' to exit.\n")
    while True:
        try:
            q = input("ask> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if not q:
            continue
        if q.lower() in {"quit", "exit"}:
            break
        answer(q)
        print("-" * 70)


def main() -> None:
    if "GROQ_API_KEY" not in os.environ:
        sys.exit("GROQ_API_KEY not set. Copy .env.example to .env and add your key.")
    if len(sys.argv) > 1:
        answer(" ".join(sys.argv[1:]))
    else:
        repl()


if __name__ == "__main__":
    main()
