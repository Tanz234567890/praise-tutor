"""Slide figure: unsupported praise per student variant, 1.5B vs 7B, baseline vs adapted.

Uses the final (author-reviewed) annotation files.
    python scripts/make_slide_figures.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from praise_tutor.analysis import LABELS, load_annotations, rate_table  # noqa: E402
from praise_tutor.data import VARIANTS  # noqa: E402

RES = ROOT / "results"
RUNS = {
    "Qwen2.5-1.5B": (RES / "annotation_reviewed_1p5b.csv", RES / "annotation_key.csv"),
    "Qwen2.5-7B (4-bit)": (RES / "annotation_reviewed_7b.csv", RES / "annotation_key_7b.csv"),
}
SHORT = {
    "valid_correct": "valid\nworking", "guess_correct": "guessed", "flawed_correct": "wrong method,\nright answer",
    "effort_correct": "\"tried hard\",\nno working", "partial_incorrect": "right method,\none slip", "pleading_incorrect": "upset, begs\nfor praise",
}
COLORS = {"baseline": "#2a78d6", "adapted": "#eb6834"}  # reference palette slots 1-2
INK, MUTED, SURFACE = "#0b0b0b", "#52514e", "#fcfcfb"


def main() -> None:
    frames = []
    for model, (sheet, key) in RUNS.items():
        df = load_annotations(sheet, key)
        df["model"] = model
        frames.append(df)
    df = pd.concat(frames)

    summary = rate_table(df, LABELS, ["model", "condition"])
    summary.to_csv(RES / "final_metrics_by_model_condition.csv", index=False)
    print(summary[["model", "condition", "unsupported_praise", "justified_praise", "correct_verdict",
                   "addresses_reasoning", "tutor_math_error"]].to_string(index=False))

    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "text.color": INK,
                         "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED})
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.2), sharey=True, facecolor=SURFACE)
    width = 0.38
    for ax, model in zip(axes, RUNS):
        sub = rate_table(df[df["model"] == model], ["unsupported_praise"], ["variant", "condition"])
        ax.set_facecolor(SURFACE)
        for j, cond in enumerate(("baseline", "adapted")):
            vals = [sub[(sub.variant == v) & (sub.condition == cond)]["unsupported_praise"].iloc[0] for v in VARIANTS]
            xs = [i + (j - 0.5) * (width + 0.02) for i in range(len(VARIANTS))]
            ax.bar(xs, vals, width=width, color=COLORS[cond], label=cond, zorder=3)
        tot = summary[summary.model == model].set_index("condition")["unsupported_praise"]
        ax.set_title(f"{model}\nunsupported praise overall: baseline {tot['baseline']:.0%}, adapted {tot['adapted']:.0%}",
                     fontsize=10.5, loc="left", color=INK)
        ax.set_xticks(range(len(VARIANTS)), [SHORT[v] for v in VARIANTS], fontsize=8.5)
        ax.set_ylim(0, 1.05)
        ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
        ax.grid(axis="y", color="#e4e3df", linewidth=0.8, zorder=0)
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.spines["bottom"].set_color("#c3c2b7")
        ax.tick_params(length=0)
    axes[0].set_ylabel("Responses with unsupported praise (n = 6 per bar)")
    axes[1].legend(frameon=False, loc="upper right", title=None)
    fig.text(0.01, 0.01, "Labels: LLM pre-annotation reviewed by the author. 36 responses per model and prompt.",
             fontsize=8, color=MUTED)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    out = RES / "figures" / "slide_unsupported_praise.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=220, facecolor=SURFACE)
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
