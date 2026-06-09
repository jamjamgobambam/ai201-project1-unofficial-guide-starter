"""
generate.py — Milestone 5 (generation layer)

Connects the ChromaDB retrieval pipeline to the Groq LLM
(llama-3.3-70b-versatile) with strict grounding guardrails.

Public surface:
    answer(query, k=4) -> dict
        Returns {"response": str, "sources": list[str], "chunks": list[dict]}

Usage:
    python3 generate.py          # runs 3 end-to-end evaluation queries
    from generate import answer  # use in app.py
"""

from __future__ import annotations

import os
from textwrap import dedent

from dotenv import load_dotenv
from groq import Groq

from build_index import retrieve

# ── Load environment ──────────────────────────────────────────────────────────
load_dotenv()

_GROQ_API_KEY = os.getenv("GROQ_API_KEY")
if not _GROQ_API_KEY:
    raise EnvironmentError(
        "GROQ_API_KEY is not set. "
        "Add it to your .env file: GROQ_API_KEY=gsk_..."
    )

# ── Constants ─────────────────────────────────────────────────────────────────
LLM_MODEL   = "llama-3.3-70b-versatile"
TEMPERATURE = 0.1      # near-zero → factual, low creativity
MAX_TOKENS  = 600      # enough for a thorough answer without padding

# ── System prompt ─────────────────────────────────────────────────────────────
# Every guardrail is explicit and unambiguous so the model cannot
# rationalize its way around them.
SYSTEM_PROMPT = dedent("""
    You are a helpful academic advisor for Columbia University Computer Science students.
    Your ONLY job is to answer questions using the student review excerpts provided
    in the context below. You have no other knowledge source.

    STRICT RULES — follow every one of them without exception:

    1. ABSOLUTE GROUNDING
       Answer exclusively from the text in the numbered [Source N] blocks supplied
       in this message. Do NOT draw on your pre-trained knowledge about Columbia,
       any professor, any course, or any university policy. If a fact is not stated
       in the provided excerpts, it does not exist for the purposes of your answer.

    2. STRICT HONESTY
       If the retrieved excerpts do not contain enough information to answer the
       question fully — or at all — respond with exactly this phrase and nothing more:
       "I cannot find sufficient information in the student reviews to answer this question."
       Do not attempt to partially answer, infer, or guess.

    3. NO SPECULATION
       The excerpts are subjective student opinions. Do not generalise them into
       structural claims about the university, departments, or degree programmes.
       Treat each opinion as one student's experience, not an objective fact.

    4. SOURCE CITATION
       Every claim in your answer must be followed by an inline citation in the
       form [Source N], where N is the number of the excerpt you drew from.
       If a point is supported by multiple excerpts, cite all of them.

    5. CONCISE FORMAT
       Write in clear prose. Do not use bullet points unless listing distinct items
       from separate sources. Keep your answer under 250 words.
""").strip()


# ── Helper: format retrieved chunks into a numbered context block ─────────────
def _build_context(chunks: list[dict]) -> str:
    """
    Converts a list of retrieved chunk dicts into the numbered [Source N] block
    format that the system prompt refers to.
    """
    parts: list[str] = []
    for i, chunk in enumerate(chunks, start=1):
        source_label = chunk["source"]
        text         = chunk["text"].strip()
        parts.append(f"[Source {i}] ({source_label})\n{text}")
    return "\n\n".join(parts)


# ── Helper: deduplicate source names for the attribution footer ───────────────
def _unique_sources(chunks: list[dict]) -> list[str]:
    seen:   set[str]  = set()
    result: list[str] = []
    for chunk in chunks:
        s = chunk["source"]
        if s not in seen:
            seen.add(s)
            result.append(s)
    return result


# ── Main public function ──────────────────────────────────────────────────────
def answer(query: str, k: int = 4) -> dict:
    """
    Full RAG pipeline: retrieve → format context → generate → attribute.

    Returns
    -------
    {
        "response": str,        # LLM answer with inline [Source N] citations
        "sources":  list[str],  # deduplicated source document names
        "chunks":   list[dict], # raw retrieved chunks (for debugging / UI expander)
    }
    """
    # ── 1. Retrieve top-k chunks ──────────────────────────────────────────────
    chunks = retrieve(query, k=k)

    # ── 2. Build the user message: context block + question ──────────────────
    context_block = _build_context(chunks)
    user_message  = (
        f"Using only the student review excerpts below, answer the question.\n\n"
        f"{context_block}\n\n"
        f"Question: {query}"
    )

    # ── 3. Call Groq LLM ─────────────────────────────────────────────────────
    client = Groq(api_key=_GROQ_API_KEY)
    chat_response = client.chat.completions.create(
        model=LLM_MODEL,
        temperature=TEMPERATURE,
        max_tokens=MAX_TOKENS,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user",   "content": user_message},
        ],
    )
    llm_text = chat_response.choices[0].message.content.strip()

    # ── 4. Programmatic source attribution footer ─────────────────────────────
    # Append a tidy "Sources consulted" section regardless of what the LLM
    # cited inline, so attribution is always present even if the model
    # omitted a citation.
    unique_srcs = _unique_sources(chunks)
    sources_footer = "\n\n---\n**Sources consulted:**\n" + "\n".join(
        f"  • {src}" for src in unique_srcs
    )
    full_response = llm_text + sources_footer

    return {
        "response": full_response,
        "sources":  unique_srcs,
        "chunks":   chunks,
    }


# ── CLI test harness ──────────────────────────────────────────────────────────
if __name__ == "__main__":
    TEST_QUERIES = [
        (
            "Q1",
            "Why do students warn against taking Agile Project Management?",
        ),
        (
            "Q2",
            "What are the differences in workload and format between "
            "Tech Interview Prep and Competitive Programming?",
        ),
        (
            "Q3",
            "What is the general consensus on Jae Woo Lee's "
            "Advanced Programming (AP) class?",
        ),
        (
            "Q5 (out-of-domain guard)",
            "What is the student consensus on the workload for Chemistry 113?",
        ),
    ]

    for label, query in TEST_QUERIES:
        print("\n" + "=" * 65)
        print(f"{label}")
        print(f"Query: {query}")
        print("=" * 65)

        result = answer(query, k=4)

        print("\n── Retrieved chunks ─────────────────────────────────────────")
        for i, chunk in enumerate(result["chunks"], start=1):
            print(f"  [Source {i}] dist={chunk['distance']} | "
                  f"{chunk['source']} (chunk {chunk['chunk_index']})")

        print("\n── LLM Response ─────────────────────────────────────────────")
        print(result["response"])
