"""Agreement between the human check subset and the LLM annotator.

    python scripts/agreement.py --human results/human_check_1p5b.csv --other results/annotation_llm_1p5b.csv
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from praise_tutor.analysis import LABELS, agreement_table  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--human", required=True)
    ap.add_argument("--other", required=True)
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    human = pd.read_csv(args.human, dtype=str, keep_default_na=False)
    other = pd.read_csv(args.other, dtype=str, keep_default_na=False)
    empty = sum(int((human[lab] == "").sum()) for lab in LABELS)
    if empty:
        sys.exit(f"{args.human} still has {empty} empty label cells.")
    cols = ["annotation_id"] + LABELS
    t = agreement_table(human[cols], other[cols]).rename(columns={"rate_1": "human_rate", "rate_2": "llm_rate"})
    print(t.to_string(index=False))
    if args.out:
        t.to_csv(args.out, index=False)


if __name__ == "__main__":
    main()
