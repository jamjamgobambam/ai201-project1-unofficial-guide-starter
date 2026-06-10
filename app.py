"""Gradio web interface for The Unofficial Guide — UNC Chapel Hill Dining."""

import gradio as gr

from query import ask
from retriever import embed_and_store

# Ingest and embed on startup
print("Starting ingestion pipeline...")
chunk_count = embed_and_store()
print(f"Ready — {chunk_count} chunks in vector store.\n")


def handle_query(question: str, use_hybrid: bool):
    if not question.strip():
        return "Please enter a question.", "", ""

    result = ask(question, use_hybrid=use_hybrid)

    sources_text = "\n".join(f"• {s}" for s in result["sources"])

    chunks_text = ""
    for c in result["chunks"]:
        dist = c.get("distance", c.get("combined_score", "N/A"))
        if isinstance(dist, float):
            chunks_text += f"[{c['source']}] (score: {dist:.3f})\n{c['text'][:300]}...\n\n"
        else:
            chunks_text += f"[{c['source']}]\n{c['text'][:300]}...\n\n"

    return result["answer"], sources_text, chunks_text


with gr.Blocks(
    title="The Unofficial Guide — UNC Dining",
    theme=gr.themes.Soft(),
) as demo:
    gr.Markdown(
        "# 🍕 The Unofficial Guide\n"
        "### UNC Chapel Hill Campus Food Survival Guide\n"
        "Ask questions about Lenoir, Chase, BOLO, meal plans, Franklin Street, "
        "late-night food, and more. Answers are grounded in student-sourced documents."
    )

    with gr.Row():
        question = gr.Textbox(
            label="Your question",
            placeholder="e.g., Where can I eat after midnight on a Tuesday?",
            lines=2,
            scale=4,
        )

    with gr.Row():
        hybrid_toggle = gr.Checkbox(
            label="Use hybrid search (semantic + keyword)",
            value=False,
        )
        ask_btn = gr.Button("Ask", variant="primary")

    with gr.Row():
        answer = gr.Textbox(label="Answer", lines=8)
        sources = gr.Textbox(label="Retrieved from", lines=4)

    with gr.Accordion("Retrieved chunks (debug)", open=False):
        chunks_display = gr.Textbox(label="Chunks", lines=10)

    ask_btn.click(
        handle_query,
        inputs=[question, hybrid_toggle],
        outputs=[answer, sources, chunks_display],
    )
    question.submit(
        handle_query,
        inputs=[question, hybrid_toggle],
        outputs=[answer, sources, chunks_display],
    )

    gr.Markdown(
        "**Example questions:**\n"
        "- Which dining hall has better food, Lenoir or Chase?\n"
        "- How do PLUS Swipes work?\n"
        "- What's the best vegan option on campus?\n"
        "- What's open late on Franklin Street?"
    )

if __name__ == "__main__":
    demo.launch()
