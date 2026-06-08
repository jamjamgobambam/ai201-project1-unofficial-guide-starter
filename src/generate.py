"""
generate.py — Grounded response generation using Groq LLM.

Key design principle: the LLM must answer ONLY from retrieved context.
If the context doesn't contain the answer, the system must say so explicitly
rather than drawing on the model's training knowledge.

Grounding is enforced through:
  1. A strict system prompt that prohibits general-knowledge answers
  2. Retrieved chunks formatted as numbered context blocks
  3. An explicit instruction to cite document names in the response
  4. Programmatic source attribution appended after generation
"""

import os
import sys
from pathlib import Path

from groq import Groq
from dotenv import load_dotenv

load_dotenv()

# ── Configuration ─────────────────────────────────────────────────────────────

GROQ_MODEL = "llama-3.3-70b-versatile"
MAX_TOKENS = 512
TEMPERATURE = 0.1  # Low temp = more deterministic, less hallucination risk


# ── System prompt ─────────────────────────────────────────────────────────────

SYSTEM_PROMPT = """You 

STRICT RULES you must follow:
1. Answer ONLY using information from the provided documents. Do not use any knowledge from your training data.
2. If the documents do not contain enough information to answer the question, say: "I don't have enough information in my documents to answer that question."
3. Always cite which document your answer comes from, using the document name in brackets — for example: [rmp_kosta_cs3354.txt].
4. Be specific and direct. Quote or closely paraphrase the documents.
5. Do NOT make inferences beyond what the documents state.
6. Do NOT add disclaimers like "based on my knowledge" or "generally speaking" — those indicate you're pulling from training data, not documents.

Format your response as:
- A direct answer to the question (2-4 sentences)
- Cited source(s) in brackets at the end of relevant sentences or at the end of your response"""


def build_context_block(retrieved_chunks: list[dict]) -> str:
    """
    Format retrieved chunks into a numbered context block for the prompt.
    Each chunk is labeled with its source document for the LLM to cite.
    """
    if not retrieved_chunks:
        return "No relevant documents found."

    blocks = []
    for i, chunk in enumerate(retrieved_chunks, start=1):
        blocks.append(
            f"[Document {i} — Source: {chunk['source']}]\n{chunk['text']}"
        )
    return "\n\n".join(blocks)


def build_user_message(query: str, context: str) -> str:
    """Construct the user message that combines context + question."""
    return f"""Here are the relevant documents retrieved for your question:

{context}

---

Question: {query}

Remember: Answer only from the documents above. If the answer isn't there, say so."""


def generate_answer(
    query: str,
    retrieved_chunks: list[dict],
    model: str = GROQ_MODEL,
    max_tokens: int = MAX_TOKENS,
) -> dict:
    """
    Generate a grounded answer from retrieved chunks using Groq.

    Args:
        query:            User's question
        retrieved_chunks: List of chunk dicts from retrieve.retrieve()
        model:            Groq model name
        max_tokens:       Max response length in tokens

    Returns:
        dict with:
            answer  (str)       — LLM response text
            sources (list[str]) — unique source filenames used (programmatic)
            chunks  (list[dict])— the retrieved chunks passed as context
    """
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise EnvironmentError(
            "GROQ_API_KEY not set. Copy .env.example to .env and add your key."
        )

    client = Groq(api_key=api_key)

    context = build_context_block(retrieved_chunks)
    user_message = build_user_message(query, context)

    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_message},
        ],
        max_tokens=max_tokens,
        temperature=TEMPERATURE,
    )

    answer_text = response.choices[0].message.content.strip()

    # Programmatic source attribution: collect unique sources from retrieved chunks
    # This guarantees attribution even if the LLM forgets to cite
    unique_sources = list(dict.fromkeys(c["source"] for c in retrieved_chunks))

    return {
        "answer": answer_text,
        "sources": unique_sources,
        "chunks": retrieved_chunks,
    }


if __name__ == "__main__":
    # Quick smoke test
    sys.path.insert(0, str(Path(__file__).parent))
    from retrieve import retrieve

    test_query = "Does Professor Kosta curve grades in CS 3354?"
    print(f"Query: {test_query}\n")

    chunks = retrieve(test_query, top_k=5)
    result = generate_answer(test_query, chunks)

    print("Answer:")
    print(result["answer"])
    print(f"\nSources: {', '.join(result['sources'])}")
