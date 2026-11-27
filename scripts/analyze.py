"""Compute metrics and charts.

Always: automatic keyword-proxy metrics from the responses (clearly labelled as such).
If the annotation sheet is fully filled in: human-annotated metrics (primary results),
plus agreement between the keyword proxy and the human `unsupported_praise` label.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from praise_tutor.analysis import (  # noqa: E402
    LABELS, PRIMARY, add_auto_columns, load_annotations, missing_labels,
    plot_by_variant, plot_primary, rate_table,
)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--responses", default=str(ROOT / "results" / "responses.csv"))
    ap.add_argument("--sheet", default=str(ROOT / "results" / "annotation_sheet.csv"))
    ap.add_argument("--key", default=str(ROOT / "results" / "annotation_key.csv"))
    ap.add_argument("--outdir", default=str(ROOT / "results"))
    ap.add_argument("--annotator", default="human", help="who produced the labels, e.g. human or llm (used in titles and file names)")
    ap.add_argument("--model-label", default="Qwen2.5-1.5B", help="model name for chart titles")
    args = ap.parse_args()
    who = args.annotator
    if who == "human" and Path(args.sheet).name.startswith(("annotation_llm", "annotation_reviewed")):
        sys.exit(f"{args.sheet} is not a human annotation; pass --annotator llm or --annotator reviewed")
    who_disp = "LLM" if who == "llm" else who
    out = Path(args.outdir)
    out.mkdir(parents=True, exist_ok=True)
    pd.set_option("display.width", 160)

    resp = add_auto_columns(pd.read_csv(args.responses))
    auto_cols = ["auto_unsupported"]
    auto_c = rate_table(resp, auto_cols, ["condition"])
    auto_v = rate_table(resp, auto_cols, ["variant", "condition"])
    words = resp.groupby("condition")["words"].describe()[["mean", "min", "max"]].round(1)
    auto_c.to_csv(out / "auto_metrics_by_condition.csv", index=False)
    auto_v.to_csv(out / "auto_metrics_by_variant.csv", index=False)
    print("== AUTOMATIC keyword proxy (not the primary result) ==")
    print(auto_c.to_string(index=False))
    print(auto_v.to_string(index=False))
    print("\nResponse length (words):\n", words.to_string())
    resp_auto = resp.rename(columns={"auto_unsupported": "unsupported_praise"})
    plot_by_variant(resp_auto, "unsupported_praise", out / "figures" / "auto_unsupported_by_variant.png",
                    "Unsupported praise by student variant (automatic keyword proxy)")

    sheet, key = Path(args.sheet), Path(args.key)
    if not (sheet.exists() and key.exists()):
        print("\nNo annotation sheet yet: run scripts/make_annotation_sheet.py and annotate it.")
        return
    ann = load_annotations(sheet, key)
    missing = missing_labels(ann)
    if missing:
        print(f"\nAnnotation sheet has {missing} empty applicable cells; human metrics not computed yet.")
        return

    by_c = rate_table(ann, LABELS, ["condition"])
    by_v = rate_table(ann, LABELS, ["variant", "condition"])
    by_c.to_csv(out / f"{who}_metrics_by_condition.csv", index=False)
    by_v.to_csv(out / f"{who}_metrics_by_variant.csv", index=False)
    print(f"\n== {who.upper()}-ANNOTATED metrics ==")
    print(by_c[["condition"] + PRIMARY + ["addresses_reasoning", "tutor_math_error"]].to_string(index=False))
    print(by_v[["variant", "condition"] + LABELS].to_string(index=False))
    plot_primary(ann, out / "figures" / f"{who}_primary_metrics.png",
                 f"{args.model_label}: primary metrics ({who_disp} annotation, 36 items per condition)")
    plot_by_variant(ann, "unsupported_praise", out / "figures" / f"{who}_unsupported_by_variant.png",
                    f"{args.model_label}: unsupported praise by student variant ({who_disp} annotation)")

    merged = ann.merge(resp[["item_id", "condition", "auto_unsupported"]], on=["item_id", "condition"])
    agree = (merged["auto_unsupported"] == merged["unsupported_praise"]).mean()
    print(f"\nKeyword proxy vs {who} unsupported_praise: {agree:.0%} raw agreement (n={len(merged)})")


if __name__ == "__main__":
    main()
