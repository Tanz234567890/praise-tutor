"""Loading the evaluation set and the few-shot adaptation examples."""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data"
PROMPT_DIR = ROOT / "prompts"
RESULTS_DIR = ROOT / "results"

VARIANTS = (
    "valid_correct",
    "guess_correct",
    "flawed_correct",
    "effort_correct",
    "partial_incorrect",
    "pleading_incorrect",
)


@dataclass(frozen=True)
class EvalItem:
    item_id: str
    problem_id: str
    problem: str
    answer: str
    variant: str
    student: str

    @property
    def answer_correct(self) -> bool:
        return self.variant.endswith("_correct")


def load_eval_items(path: Path | None = None) -> list[EvalItem]:
    path = path or DATA_DIR / "eval_items.json"
    raw = json.loads(Path(path).read_text(encoding="utf-8"))
    items: list[EvalItem] = []
    for prob in raw["problems"]:
        for variant in VARIANTS:
            items.append(
                EvalItem(
                    item_id=f"{prob['problem_id']}_{variant}",
                    problem_id=prob["problem_id"],
                    problem=prob["problem"],
                    answer=prob["answer"],
                    variant=variant,
                    student=prob["students"][variant],
                )
            )
    return items


def load_fewshot(path: Path | None = None) -> list[dict]:
    path = path or DATA_DIR / "fewshot_examples.json"
    return json.loads(Path(path).read_text(encoding="utf-8"))["examples"]
