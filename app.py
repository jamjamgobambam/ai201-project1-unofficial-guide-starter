import gradio as gr
from generate import answer
def handle_query(question):
    result = answer(question)
    sources = "\n".join(f". {s}" for s in result["sources"])
    return result["answer"],sources

with gr.Blocks() as demo:
    inp = gr.Textbox(label="Enter your question here")
    btn = gr.Button("Ask")
    response = gr.Textbox(label="Answer", lines=8)
    sources = gr.Textbox(label="Retrieved From", lines=4)
    btn.click(handle_query, inputs=inp, outputs=[response,sources])
    inp.submit(handle_query, inputs=inp, outputs=[response,sources])
demo.launch()