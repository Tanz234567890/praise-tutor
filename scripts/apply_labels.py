"""Turn a compact label file (TSV: id, six labels, note) into a filled copy of an annotation sheet.

    python scripts/apply_labels.py --sheet results/annotation_sheet.csv \
        --labels results/llm_labels_1p5b.tsv --out results/annotation_llm_1p5b.csv
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from praise_tutor.analysis import LABELS, label_applies  # noqa: E402


def read_labels(path: Path) -> dict[str, tuple[list[str], str]]:
    out = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        parts = line.split("\t")
        vals = parts[1].split()
        if len(vals) != len(LABELS):
            raise ValueError(f"{parts[0]}: expected {len(LABELS)} labels, got {vals}")
        out[parts[0]] = (vals, parts[2] if len(parts) > 2 else "")
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--sheet", required=True)
    ap.add_argument("--labels", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    sheet = pd.read_csv(args.sheet, dtype=str, keep_default_na=False)
    labels = read_labels(Path(args.labels))
    missing = set(sheet["annotation_id"]) - set(labels)
    if missing:
        sys.exit(f"No labels for {sorted(missing)}")
    for i, row in sheet.iterrows():
        vals, note = labels[row["annotation_id"]]
        for lab, v in zip(LABELS, vals):
            applies = label_applies(lab, row["variant"])
            if applies == (v == "-"):
                sys.exit(f"{row['annotation_id']} {lab}: value {v!r} but applies={applies}")
            sheet.at[i, lab] = "NA" if v == "-" else v
        sheet.at[i, "note"] = note
    sheet.to_csv(args.out, index=False, encoding="utf-8-sig")
    print(f"Wrote {len(sheet)} labelled rows to {args.out}")


if __name__ == "__main__":
    main()
