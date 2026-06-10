"""Grounded response generation using Groq LLM."""

from groq import Groq

from config import GROQ_API_KEY, LLM_MODEL

GROUNDING_SYSTEM_PROMPT = """You are The Unofficial Guide, a UNC Chapel Hill campus dining assistant.

Answer the student's question using ONLY the information in the provided document excerpts below.

Rules:
- Do NOT use any knowledge from your training data about UNC Chapel Hill, Chapel Hill, or dining in general.
- If the provided excerpts do not contain enough information to answer, say: "I don't have enough information in my sources to answer that question."
- Do NOT guess, speculate, or fill in gaps.
- Cite the source document filename for every claim you make, using the format [Source: filename.txt].
- If multiple sources support your answer, cite each one.
- Keep answers concise and practical — write like a helpful upperclassman, not a brochure."""

_client = None


def _get_client() -> Groq:
    global _client
    if _client is None:
        if not GROQ_API_KEY or GROQ_API_KEY == "your_key_here":
            raise ValueError(
                "GROQ_API_KEY not set. Copy .env.example to .env and add your key from console.groq.com"
            )
        _client = Groq(api_key=GROQ_API_KEY)
    return _client


def _format_context(chunks: list[dict]) -> str:
    """Format retrieved chunks with clear source labels for the LLM."""
    if not chunks:
        return "No relevant documents were found."

    parts = []
    for i, chunk in enumerate(chunks, 1):
        parts.append(
            f"--- Excerpt {i} [Source: {chunk['source']}] ---\n{chunk['text']}"
        )
    return "\n\n".join(parts)


def generate_response(query: str, chunks: list[dict]) -> str:
    """
    Generate a grounded response from retrieved chunks.

    Args:
        query: The user's question.
        chunks: Retrieved chunks with text and source metadata.

    Returns:
        The LLM's grounded response as a plain string.
    """
    client = _get_client()
    context = _format_context(chunks)

    user_message = f"""Here are the relevant excerpts from student dining guides:

{context}

---

Student question: {query}

Answer using only the excerpts above. Cite sources."""

    response = client.chat.completions.create(
        model=LLM_MODEL,
        messages=[
            {"role": "system", "content": GROUNDING_SYSTEM_PROMPT},
            {"role": "user", "content": user_message},
        ],
        temperature=0.1,
        max_tokens=1024,
    )

    return response.choices[0].message.content
