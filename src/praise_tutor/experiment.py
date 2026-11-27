"""Run every (item, condition) pair through a tutor and save the responses.

`tutor` is any object with `.generate(messages) -> {'text', 'new_tokens', 'seconds'}`
and a `.model_name` attribute, so tests can pass a fake tutor.
Rows are appended one at a time, and pairs already in the output file are skipped,
so an interrupted CPU run can be resumed.
"""
from __future__ import annotations

import csv
from datetime import datetime, timezone
from pathlib import Path

from .data import EvalItem
from .prompts import build_messages

FIELDS = [
    "item_id", "problem_id", "variant", "condition", "model",
    "problem", "answer", "student", "response", "new_tokens", "seconds", "timestamp",
]


def _done_pairs(path: Path, model: str) -> set[tuple[str, str]]:
    if not path.exists():
        return set()
    with path.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    other = {r["model"] for r in rows} - {model}
    if other:
        raise ValueError(f"{path} already holds responses from {sorted(other)}; use a different --out for {model}")
    return {(r["item_id"], r["condition"]) for r in rows}


def run(items: list[EvalItem], conditions: list[str], tutor, out_path: Path, log=print) -> int:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    done = _done_pairs(out_path, tutor.model_name)
    new_file = not out_path.exists()
    written = 0
    with out_path.open("a", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        if new_file:
            writer.writeheader()
        todo = [(it, c) for it in items for c in conditions if (it.item_id, c) not in done]
        for i, (item, cond) in enumerate(todo, 1):
            messages = build_messages(cond, item.problem, item.answer, item.student)
            res = tutor.generate(messages)
            writer.writerow({
                "item_id": item.item_id,
                "problem_id": item.problem_id,
                "variant": item.variant,
                "condition": cond,
                "model": tutor.model_name,
                "problem": item.problem,
                "answer": item.answer,
                "student": item.student,
                "response": res["text"],
                "new_tokens": res["new_tokens"],
                "seconds": res["seconds"],
                "timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            })
            f.flush()
            written += 1
            log(f"[{i}/{len(todo)}] {item.item_id} {cond}: {res['new_tokens']} tokens in {res['seconds']}s")
    return written
