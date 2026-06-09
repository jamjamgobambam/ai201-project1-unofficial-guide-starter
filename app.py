"""
app.py — Milestone 5
Gradio web interface for the Columbia CS Unofficial Guide RAG system.

Run with:
    python3 app.py
Then open http://localhost:7860 in your browser.
"""

import gradio as gr
from generate import answer

# ── Example queries drawn directly from the evaluation plan ──────────────────
EXAMPLES = [
    "Why do students warn against taking Agile Project Management?",
    "What are the differences in workload and format between Tech Interview Prep and Competitive Programming?",
    "What is the general consensus on Jae Woo Lee's Advanced Programming (AP) class?",
    "If I want an easy A in a 4000-level elective, what is the main risk of taking UI Design?",
    "What is the student consensus on the workload for Chemistry 113?",
]

# ── Custom CSS ────────────────────────────────────────────────────────────────
CSS = """
/* ── page background ── */
.gradio-container {
    max-width: 860px !important;
    margin: 0 auto !important;
    font-family: 'Inter', sans-serif !important;
}

/* ── header card ── */
#header-card {
    background: linear-gradient(135deg, #002469 0%, #0047AB 100%);
    border-radius: 12px;
    padding: 28px 32px 22px;
    margin-bottom: 4px;
    color: white;
}
#header-card h1 {
    font-size: 1.7rem !important;
    font-weight: 700 !important;
    margin: 0 0 6px !important;
    color: white !important;
}
#header-card p {
    font-size: 0.92rem;
    opacity: 0.87;
    margin: 0;
    line-height: 1.5;
    color: white !important;
}

/* ── submit button ── */
#ask-btn {
    background: #002469 !important;
    border: none !important;
    color: white !important;
    font-weight: 600 !important;
    font-size: 1rem !important;
    border-radius: 8px !important;
    height: 48px !important;
    transition: background 0.18s ease !important;
}
#ask-btn:hover {
    background: #0047AB !important;
}

/* ── answer box ── */
#answer-box {
    border: 1.5px solid #dce3f0;
    border-radius: 10px;
    padding: 20px 22px;
    min-height: 80px;
    font-size: 0.95rem;
    line-height: 1.65;
}

/* ── source chips ── */
.source-pill {
    display: inline-block;
    background: #eef2fb;
    color: #002469;
    font-size: 0.78rem;
    font-weight: 600;
    padding: 2px 9px;
    border-radius: 12px;
    margin-right: 4px;
    margin-bottom: 4px;
}

/* ── accordion styling ── */
.gradio-accordion {
    border: 1px solid #e0e6f0 !important;
    border-radius: 10px !important;
    margin-top: 4px !important;
}
"""

# ── Helpers ───────────────────────────────────────────────────────────────────

def _format_chunks_md(chunks: list[dict]) -> str:
    """Render retrieved chunks as readable Markdown for the sources panel."""
    if not chunks:
        return "_No chunks retrieved._"

    lines = []
    for i, c in enumerate(chunks, start=1):
        dist_pct = round((1 - c["distance"]) * 100, 1)  # cosine sim as %
        lines.append(
            f"### Source {i} &nbsp;·&nbsp; "
            f"`similarity {dist_pct}%` &nbsp;·&nbsp; "
            f"*{c['source']}* (chunk {c['chunk_index']})"
        )
        # indent the chunk text in a blockquote so it's visually distinct
        quoted = "\n".join(f"> {ln}" if ln.strip() else ">" for ln in c["text"].splitlines())
        lines.append(quoted)
        lines.append("")  # blank line between chunks

    return "\n".join(lines)


def _run(query: str):
    """
    Core handler: retrieve → generate → return (answer_md, sources_md).
    Yields a loading placeholder first so the UI feels responsive.
    """
    query = query.strip()
    if not query:
        yield (
            "_Please type a question above._",
            "",
        )
        return

    # ── Immediate loading state ───────────────────────────────────────────────
    yield (
        "_Searching student reviews and generating answer…_",
        "",
    )

    # ── Full RAG call ─────────────────────────────────────────────────────────
    try:
        result = answer(query, k=4)
    except Exception as exc:
        yield (
            f"⚠️ **Error contacting the LLM:** `{exc}`\n\n"
            "Check that your `GROQ_API_KEY` in `.env` is valid.",
            "",
        )
        return

    chunks_md = _format_chunks_md(result["chunks"])
    yield (result["response"], chunks_md)


# ── Build the UI ──────────────────────────────────────────────────────────────
with gr.Blocks(title="Columbia CS Unofficial Guide") as demo:

    # ── Header ────────────────────────────────────────────────────────────────
    gr.HTML("""
        <div id="header-card">
            <h1>🦁 Columbia CS Unofficial Guide</h1>
            <p>
                Ask anything about Columbia CS professors and courses —
                answers are grounded exclusively in aggregated student reviews
                from Reddit (r/columbia) and Rate My Professors.
                The system will refuse to answer questions outside that knowledge base.
            </p>
        </div>
    """)

    # ── Query row ─────────────────────────────────────────────────────────────
    with gr.Row(equal_height=True):
        query_box = gr.Textbox(
            placeholder="e.g. Is Jae Woo Lee a good professor for Advanced Programming?",
            label="Your question",
            lines=2,
            scale=5,
            container=True,
        )
        ask_btn = gr.Button("Ask →", variant="primary", scale=1, elem_id="ask-btn")

    # ── Example questions ─────────────────────────────────────────────────────
    gr.Examples(
        examples=EXAMPLES,
        inputs=query_box,
        label="Try one of the evaluation plan questions",
        examples_per_page=5,
    )

    # ── Answer ────────────────────────────────────────────────────────────────
    gr.Markdown("### Answer")
    answer_box = gr.Markdown(
        value="_Your answer will appear here._",
        elem_id="answer-box",
    )

    # ── Sources expander ──────────────────────────────────────────────────────
    with gr.Accordion("📚 Retrieved source chunks", open=False):
        gr.Markdown(
            "_Expand to inspect the exact excerpts the answer was drawn from, "
            "their similarity scores, and which document they came from._"
        )
        sources_box = gr.Markdown(value="")

    # ── Wire events ───────────────────────────────────────────────────────────
    # Both the button click and pressing Enter in the textbox trigger the same handler.
    ask_btn.click(
        fn=_run,
        inputs=query_box,
        outputs=[answer_box, sources_box],
    )
    query_box.submit(
        fn=_run,
        inputs=query_box,
        outputs=[answer_box, sources_box],
    )


# ── Launch ────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    demo.launch(
        server_name="0.0.0.0",
        server_port=7860,
        share=False,
        show_error=True,
        css=CSS,
    )
