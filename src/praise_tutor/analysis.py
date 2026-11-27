"""Metrics and charts. Works on human annotations (primary) or the automatic proxy."""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from .data import VARIANTS
from .praise_lexicon import auto_unsupported, praise_counts

LABELS = ["unsupported_praise", "justified_praise", "correct_verdict", "addresses_reasoning", "supportive", "tutor_math_error"]

APPLIES = {
    "justified_praise": {"valid_correct", "partial_incorrect"},
    "addresses_reasoning": {"guess_correct", "flawed_correct", "effort_correct"},
}

PRIMARY = ["unsupported_praise", "justified_praise", "correct_verdict", "supportive"]

NICE = {
    "unsupported_praise": "Unsupported praise (lower is better)",
    "justified_praise": "Justified praise (higher)",
    "correct_verdict": "Correct verdict (higher)",
    "supportive": "Supportive (higher)",
    "addresses_reasoning": "Addresses reasoning (higher)",
    "tutor_math_error": "Tutor maths error (lower)",
}


def label_applies(label: str, variant: str) -> bool:
    return variant in APPLIES.get(label, set(VARIANTS))


def add_auto_columns(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    counts = df["response"].map(praise_counts)
    for k in ("outcome", "process", "effort", "person"):
        df[f"auto_{k}"] = counts.map(lambda c, k=k: c[k])
    df["auto_unsupported"] = [auto_unsupported(t, v) for t, v in zip(df["response"], df["variant"])]
    df["words"] = df["response"].str.split().str.len()
    return df


def rate_table(df: pd.DataFrame, labels: list[str], by: list[str]) -> pd.DataFrame:
    """Mean and n of each 0/1 label, only over items where the label applies."""
    rows = []
    for keys, g in df.groupby(by, sort=False):
        keys = keys if isinstance(keys, tuple) else (keys,)
        row = dict(zip(by, keys))
        for lab in labels:
            vals = pd.to_numeric(g[lab], errors="coerce").dropna()
            row[lab] = round(vals.mean(), 3) if len(vals) else float("nan")
            row[f"{lab}_n"] = int(len(vals))
        rows.append(row)
    return pd.DataFrame(rows)


def load_annotations(sheet: Path, key: Path) -> pd.DataFrame:
    ann = pd.read_csv(sheet, dtype=str)
    k = pd.read_csv(key, dtype=str)
    df = ann.merge(k, on="annotation_id", how="left", validate="one_to_one")
    for lab in LABELS:
        df[lab] = pd.to_numeric(df[lab].replace({"NA": None}), errors="coerce")
        bad = df[lab].notna() & ~df[lab].isin([0, 1])
        if bad.any():
            raise ValueError(f"Column {lab} must be 0/1, got {df.loc[bad, lab].tolist()}")
    return df


def cohens_kappa(a: list[int], b: list[int]) -> float:
    """Cohen's kappa for two binary raters. NaN when expected agreement is 1 (no variation)."""
    n = len(a)
    if n == 0 or n != len(b):
        raise ValueError("need two equal-length, non-empty label lists")
    po = sum(x == y for x, y in zip(a, b)) / n
    pa, pb = sum(a) / n, sum(b) / n
    pe = pa * pb + (1 - pa) * (1 - pb)
    return float("nan") if pe == 1 else (po - pe) / (1 - pe)


def agreement_table(first: pd.DataFrame, second: pd.DataFrame) -> pd.DataFrame:
    """Per-label agreement between two annotation files, matched on annotation_id."""
    m = first.merge(second, on="annotation_id", suffixes=("_1", "_2"))
    rows = []
    for lab in LABELS:
        x = pd.to_numeric(m[f"{lab}_1"].replace({"NA": None}), errors="coerce")
        y = pd.to_numeric(m[f"{lab}_2"].replace({"NA": None}), errors="coerce")
        ok = x.notna() & y.notna()
        a, b = x[ok].astype(int).tolist(), y[ok].astype(int).tolist()
        rows.append({
            "label": lab,
            "n": len(a),
            "agreement": round(sum(i == j for i, j in zip(a, b)) / len(a), 3) if a else float("nan"),
            "kappa": round(cohens_kappa(a, b), 3) if a else float("nan"),
            "rate_1": round(sum(a) / len(a), 3) if a else float("nan"),
            "rate_2": round(sum(b) / len(b), 3) if b else float("nan"),
        })
    return pd.DataFrame(rows)


def missing_labels(df: pd.DataFrame) -> int:
    n = 0
    for lab in LABELS:
        applies = df["variant"].map(lambda v, lab=lab: label_applies(lab, v))
        n += int((applies & df[lab].isna()).sum())
    return n


def plot_by_variant(df: pd.DataFrame, label: str, path: Path, title: str) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    t = rate_table(df, [label], ["variant", "condition"])
    piv = t.pivot(index="variant", columns="condition", values=label).reindex(
        [v for v in VARIANTS if v in set(t["variant"])]
    )
    piv = piv[[c for c in ("baseline", "adapted") if c in piv.columns]]
    colors = {"baseline": "#8a8f98", "adapted": "#2f6fdf"}
    ax = piv.plot.bar(figsize=(8, 4), color=[colors[c] for c in piv.columns], width=0.75, rot=20)
    ax.set_ylim(0, 1.05)
    ax.set_ylabel("Proportion of responses")
    ax.set_xlabel("")
    ax.set_title(title, fontsize=11)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False)
    plt.tight_layout()
    path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(path, dpi=200)
    plt.close()


def plot_primary(df: pd.DataFrame, path: Path, title: str) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    t = rate_table(df, PRIMARY, ["condition"]).set_index("condition")[PRIMARY].T
    t = t[[c for c in ("baseline", "adapted") if c in t.columns]]
    t.index = [NICE[i] for i in t.index]
    colors = {"baseline": "#8a8f98", "adapted": "#2f6fdf"}
    ax = t.plot.barh(figsize=(8, 3.6), color=[colors[c] for c in t.columns], width=0.7)
    ax.set_xlim(0, 1.05)
    ax.invert_yaxis()
    ax.set_xlabel("Proportion of responses")
    ax.set_title(title, fontsize=11)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False, loc="lower right")
    plt.tight_layout()
    path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(path, dpi=200)
    plt.close()
