"""
app.py — Gradio web UI for the UTA Unofficial Guide RAG system.

Run with: python app.py
Then open: http://localhost:7860
"""

import sys
from pathlib import Path

import gradio as gr  # must import before src/ is on sys.path (avoids chunk.py shadowing stdlib)

# Allow importing from src/
sys.path.insert(0, str(Path(__file__).parent / "src"))

from query import ask


# ── Query handler ─────────────────────────────────────────────────────────────

def handle_query(question: str) -> tuple[str, str, str]:
    """
    Process a user query and return (answer, sources, retrieved_context).
    Returns three strings for the three output panels.
    """
    if not question or not question.strip():
        return (
            "Please enter a question.",
            "",
            "",
        )

    try:
        result = ask(question.strip())
    except RuntimeError as e:
        # Vector store not built yet
        return (
            f"⚠️ Setup needed: {e}\n\nRun: python src/embed.py",
            "",
            "",
        )
    except EnvironmentError as e:
        return (
            f"⚠️ API key missing: {e}",
            "",
            "",
        )
    except Exception as e:
        return (
            f"Error: {e}",
            "",
            "",
        )

    # Format sources
    sources_text = "\n".join(
        f"• {src}" for src in result["sources"]
    )

    # Format retrieved chunks for transparency panel
    chunks_lines = []
    for r in result["chunks"]:
        chunks_lines.append(
            f"[Rank {r['rank']} | Similarity distance: {r['distance']:.3f}]\n"
            f"Source: {r['source']}\n"
            f"{r['text']}\n"
        )
    chunks_text = "\n─────────────────────────────────────\n".join(chunks_lines)

    return result["answer"], sources_text, chunks_text


# ── Example questions ─────────────────────────────────────────────────────────

EXAMPLES = [
    "Does Professor Kosta curve grades in CS 3354?",
    "Is the textbook required for CS 4308 with Huang?",
    "How hard are the exams in Math 2425 with Tariq?",
    "What do students say about Chen's CSE 4309 workload?",
    "Is ENGR 1250 a good first engineering course at UTA?",
    "What's the best way to prepare for Huang's CS 4308 exams?",
    "Does Morrison give feedback on drafts in ENGL 1301?",
]


# ── Gradio UI ─────────────────────────────────────────────────────────────────

CSS = """
.answer-box textarea { font-size: 15px !important; line-height: 1.6 !important; }
.sources-box textarea { font-family: monospace !important; font-size: 13px !important; }
.chunks-box textarea { font-family: monospace !important; font-size: 12px !important; }
footer { display: none !important; }
"""

with gr.Blocks(
    title="UTA Unofficial Guide",
    theme=gr.themes.Soft(primary_hue="blue"),
    css=CSS,
) as demo:

    gr.Markdown(
        """
# 🎓 UTA Unofficial Guide
### Ask anything about UTA courses and professors — answered from real student reviews
*Powered by RAG: student-generated documents + semantic search + grounded LLM responses*
        """
    )

    with gr.Row():
        with gr.Column(scale=3):
            question_input = gr.Textbox(
                label="Your question",
                placeholder="e.g. Does Professor Kosta curve grades in CS 3354?",
                lines=2,
                elem_id="question-input",
            )
            with gr.Row():
                ask_btn = gr.Button("Ask", variant="primary", scale=2)
                clear_btn = gr.Button("Clear", scale=1)

        with gr.Column(scale=1):
            gr.Markdown("**Try these examples:**")
            for ex in EXAMPLES[:5]:
                gr.Button(ex, size="sm").click(
                    fn=lambda q=ex: q,
                    outputs=question_input,
                )

    gr.Markdown("---")

    with gr.Row():
        with gr.Column(scale=2):
            answer_output = gr.Textbox(
                label="Answer",
                lines=8,
                interactive=False,
                elem_classes=["answer-box"],
            )
            sources_output = gr.Textbox(
                label="📄 Retrieved from (source documents)",
                lines=4,
                interactive=False,
                elem_classes=["sources-box"],
            )

        with gr.Column(scale=1):
            chunks_output = gr.Textbox(
                label="🔍 Retrieved chunks (transparency view)",
                lines=20,
                interactive=False,
                elem_classes=["chunks-box"],
            )

    # Wire up events
    ask_btn.click(
        fn=handle_query,
        inputs=question_input,
        outputs=[answer_output, sources_output, chunks_output],
    )
    question_input.submit(
        fn=handle_query,
        inputs=question_input,
        outputs=[answer_output, sources_output, chunks_output],
    )
    clear_btn.click(
        fn=lambda: ("", "", "", ""),
        outputs=[question_input, answer_output, sources_output, chunks_output],
    )

    gr.Markdown(
        """
---
**About this system:** Answers are generated from a corpus of UTA student reviews
(Rate My Professors exports and r/utarlington threads). The system uses
`all-MiniLM-L6-v2` for semantic search and `llama-3.3-70b-versatile` (Groq) for
grounded response generation. Responses cite source documents and are limited to
information found in the document corpus.
        """
    )


if __name__ == "__main__":
    print("Starting UTA Unofficial Guide...")
    print("Open: http://localhost:7860")
    demo.launch(server_port=7860, show_error=True)
