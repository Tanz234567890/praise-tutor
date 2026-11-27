"""Author review of the LLM pre-annotation ("option 2").

make:   one sheet with all 144 responses and the LLM's labels pre-filled, still blinded to condition.
        The author checks every row, edits any label they disagree with, and types y in `reviewed`.
apply:  writes the reviewed labels back as annotation files and reports how many labels the author changed.

    python scripts/review_sheet.py make
    python scripts/review_sheet.py apply
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from praise_tutor.analysis import LABELS  # noqa: E402

RES = ROOT / "results"
MODELS = {"1.5B": RES / "annotation_llm_1p5b.csv", "7B": RES / "annotation_llm_7b.csv"}
OUT_NAMES = {"1.5B": RES / "annotation_reviewed_1p5b.csv", "7B": RES / "annotation_reviewed_7b.csv"}
SHEET = RES / "review_sheet.csv"
FLAG_WORDS = ("borderline", "ambiguous")


def make() -> None:
    if SHEET.exists():
        sys.exit(f"{SHEET} already exists; not overwriting your review.")
    frames = []
    for model, path in MODELS.items():
        df = pd.read_csv(path, dtype=str, keep_default_na=False)
        df.insert(0, "model", model)
        frames.append(df)
    sheet = pd.concat(frames, ignore_index=True).rename(columns={"note": "llm_note"})
    sheet["check_closely"] = ["YES" if any(w in n.lower() for w in FLAG_WORDS) else "" for n in sheet["llm_note"]]
    sheet["reviewed"] = ""
    sheet["author_note"] = ""
    sheet.to_csv(SHEET, index=False, encoding="utf-8-sig")
    print(f"Wrote {len(sheet)} rows to {SHEET} ({(sheet['check_closely'] == 'YES').sum()} flagged to check closely)")


def apply() -> None:
    sheet = pd.read_csv(SHEET, dtype=str, keep_default_na=False)
    todo = sheet[sheet["reviewed"].str.strip().str.lower() != "y"]
    if len(todo):
        sys.exit(f"{len(todo)} rows not marked reviewed (y), e.g. {todo[['model', 'annotation_id']].head(5).values.tolist()}")
    changed_total, n_total = 0, 0
    for model, path in MODELS.items():
        orig = pd.read_csv(path, dtype=str, keep_default_na=False).set_index("annotation_id")
        rev = sheet[sheet["model"] == model].set_index("annotation_id")
        out = orig.copy()
        for lab in LABELS:
            new = rev[lab].str.strip().reindex(orig.index)
            bad = ~new.isin(["0", "1", "NA"])
            if bad.any():
                sys.exit(f"{model} {lab}: values must be 0, 1 or NA; got {new[bad].to_dict()}")
            if ((orig[lab] == "NA") != (new == "NA")).any():
                sys.exit(f"{model} {lab}: an NA cell was changed or a label cell was set to NA")
            diff = (orig[lab] != new) & (new != "NA")
            changed_total += int(diff.sum())
            n_total += int((new != "NA").sum())
            out[lab] = new
            for aid in diff[diff].index:
                print(f"  {model} {aid} {lab}: LLM {orig.at[aid, lab]} -> author {new[aid]}")
        out["note"] = (rev["author_note"].reindex(orig.index).fillna("") + " | LLM: " + orig["note"]).str.strip(" |")
        out.reset_index().to_csv(OUT_NAMES[model], index=False, encoding="utf-8-sig")
        print(f"Wrote {OUT_NAMES[model]}")
    print(f"Author changed {changed_total} of {n_total} applicable labels ({changed_total / n_total:.1%}).")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("action", choices=["make", "apply"])
    {"make": make, "apply": apply}[ap.parse_args().action]()
