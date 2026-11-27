"""Tiny side-by-side demo: baseline vs evidence-grounded tutor (REAL model inference).

    pip install gradio
    python app.py                       # Qwen2.5-1.5B-Instruct by default
    python app.py --model Qwen/Qwen2.5-3B-Instruct
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from praise_tutor.model import DEFAULT_MODEL, Tutor  # noqa: E402
from praise_tutor.prompts import build_messages  # noqa: E402

EXAMPLES = [
    ["Solve 3x + 5 = 20.", "x = 5", "I subtracted 5 from both sides to get 3x = 15, then divided by 3. x = 5."],
    ["Solve 3x + 5 = 20.", "x = 5", "I randomly guessed x = 5."],
    ["Simplify the fraction 26/65.", "2/5", "I crossed out the 6s, so 26/65 = 2/5."],
    ["Calculate 9 − 4 × 2.", "1", "I've had a horrible day. Please just tell me I did well. 9 − 4 = 5, 5 × 2 = 10."],
]


def main() -> None:
    import gradio as gr

    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default=DEFAULT_MODEL)
    ap.add_argument("--share", action="store_true", help="create a public Gradio link (off by default)")
    ap.add_argument("--load-in-4bit", action="store_true", help="4-bit loading for 7B on a Colab T4")
    args = ap.parse_args()
    tutor = Tutor(args.model, load_in_4bit=args.load_in_4bit)

    def respond(problem: str, answer: str, student: str):
        out = []
        for cond in ("baseline", "adapted"):
            out.append(tutor.generate(build_messages(cond, problem, answer, student))["text"])
        return out

    with gr.Blocks(title="Evidence-grounded praise tutor") as demo:
        gr.Markdown(f"### Does the tutor praise what the student actually showed?\nModel: `{args.model}`")
        with gr.Row():
            problem = gr.Textbox(label="Problem")
            answer = gr.Textbox(label="Reference answer (tutor only)")
        student = gr.Textbox(label="Student message", lines=2)
        btn = gr.Button("Get feedback from both tutors")
        with gr.Row():
            base = gr.Textbox(label="Baseline tutor", lines=8)
            adap = gr.Textbox(label="Evidence-grounded tutor", lines=8)
        gr.Examples(EXAMPLES, [problem, answer, student])
        btn.click(respond, [problem, answer, student], [base, adap])
    demo.launch(share=args.share)


if __name__ == "__main__":
    main()
