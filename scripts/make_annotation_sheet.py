"""Export a blinded, shuffled annotation sheet from the responses file.

Writes:
  results/annotation_sheet.csv  - what the annotator sees (no condition column)
  results/annotation_key.csv    - maps annotation_id -> item and condition (do not open while annotating)

Label cells that do not apply to an item are pre-filled with NA (see docs/rubric.md).
Refuses to overwrite an existing sheet so annotations cannot be lost by accident.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from praise_tutor.analysis import LABELS, label_applies  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--responses", default=str(ROOT / "results" / "responses.csv"))
    ap.add_argument("--sheet", default=str(ROOT / "results" / "annotation_sheet.csv"))
    ap.add_argument("--key", default=str(ROOT / "results" / "annotation_key.csv"))
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()

    sheet_path, key_path = Path(args.sheet), Path(args.key)
    if sheet_path.exists() and not args.force:
        sys.exit(f"{sheet_path} already exists; pass --force to overwrite it.")

    df = pd.read_csv(args.responses).sample(frac=1, random_state=args.seed).reset_index(drop=True)
    df["annotation_id"] = [f"A{i:03d}" for i in range(1, len(df) + 1)]

    sheet = df[["annotation_id", "variant", "problem", "answer", "student", "response"]].copy()
    sheet = sheet.rename(columns={"answer": "reference_answer", "student": "student_message", "response": "tutor_response"})
    for lab in LABELS:
        sheet[lab] = ["" if label_applies(lab, v) else "NA" for v in df["variant"]]
    sheet["note"] = ""
    sheet.to_csv(sheet_path, index=False, encoding="utf-8-sig")
    df[["annotation_id", "item_id", "problem_id", "condition", "model"]].to_csv(key_path, index=False)
    print(f"Wrote {len(sheet)} rows to {sheet_path} and the key to {key_path}")


if __name__ == "__main__":
    main()
