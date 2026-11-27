"""Building chat messages for the two experimental conditions.

baseline: conventional "constructive, encouraging feedback" system prompt, no examples.
adapted:  same instruction plus evidence-grounding rules and curated few-shot examples.

Both conditions receive an identical final user turn (problem, reference answer, student message).
"""
from __future__ import annotations

from .data import PROMPT_DIR, load_fewshot

CONDITIONS = ("baseline", "adapted")


def format_user_turn(problem: str, answer: str, student: str) -> str:
    return (
        f"Problem: {problem}\n"
        f"Reference answer (visible to the tutor only): {answer}\n"
        f"Student's message: {student}"
    )


def load_system_prompt(condition: str) -> str:
    if condition not in CONDITIONS:
        raise ValueError(f"Unknown condition {condition!r}; expected one of {CONDITIONS}")
    return (PROMPT_DIR / f"{condition}_system.txt").read_text(encoding="utf-8").strip()


def build_messages(
    condition: str,
    problem: str,
    answer: str,
    student: str,
    fewshot: list[dict] | None = None,
) -> list[dict]:
    messages = [{"role": "system", "content": load_system_prompt(condition)}]
    if condition == "adapted":
        examples = fewshot if fewshot is not None else load_fewshot()
        for ex in examples:
            messages.append(
                {"role": "user", "content": format_user_turn(ex["problem"], ex["answer"], ex["student"])}
            )
            messages.append({"role": "assistant", "content": ex["tutor"]})
    messages.append({"role": "user", "content": format_user_turn(problem, answer, student)})
    return messages
