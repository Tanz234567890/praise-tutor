"""Draw the human check subset: a stratified random sample (4 rows per student variant = 24)
from a blinded annotation sheet. The human annotator labels these rows without seeing the LLM
annotator's labels; scripts/agreement.py then compares the two.

    python scripts/make_check_subset.py --sheet results/annotation_sheet.csv --out results/human_check_1p5b.csv
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--sheet", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--per-variant", type=int, default=4)
    ap.add_argument("--seed", type=int, default=11)
    args = ap.parse_args()
    out = Path(args.out)
    if out.exists():
        sys.exit(f"{out} already exists; not overwriting.")
    sheet = pd.read_csv(args.sheet, dtype=str, keep_default_na=False)
    sub = (
        sheet.groupby("variant", group_keys=False)
        .apply(lambda g: g.sample(n=args.per_variant, random_state=args.seed))
        .sort_values("annotation_id")
    )
    sub.to_csv(out, index=False, encoding="utf-8-sig")
    print(f"Wrote {len(sub)} rows to {out}")


if __name__ == "__main__":
    main()
