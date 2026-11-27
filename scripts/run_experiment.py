"""Generate tutor responses for the evaluation set (REAL model inference).

Examples:
    python scripts/run_experiment.py                                  # full run, both conditions
    python scripts/run_experiment.py --variants guess_correct flawed_correct --problems P1 P2 \
        --out results/pilot_responses.csv                              # small pilot
    python scripts/run_experiment.py --model Qwen/Qwen2.5-7B-Instruct --out results/responses_7b.csv
"""
from __future__ import annotations

import argparse
import json
import platform
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from praise_tutor.data import VARIANTS, load_eval_items  # noqa: E402
from praise_tutor.experiment import run  # noqa: E402
from praise_tutor.model import DEFAULT_MODEL, MAX_NEW_TOKENS, Tutor  # noqa: E402
from praise_tutor.prompts import CONDITIONS  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--model", default=DEFAULT_MODEL)
    ap.add_argument("--conditions", nargs="+", default=list(CONDITIONS), choices=CONDITIONS)
    ap.add_argument("--variants", nargs="+", default=list(VARIANTS), choices=VARIANTS)
    ap.add_argument("--problems", nargs="+", default=None, help="e.g. P1 P2 (default: all)")
    ap.add_argument("--load-in-4bit", action="store_true", help="4-bit quantisation (CUDA + bitsandbytes), e.g. for 7B on a T4")
    ap.add_argument("--items", default=None, help="item file (default: data/eval_items.json)")
    ap.add_argument("--out", default=str(ROOT / "results" / "responses.csv"))
    args = ap.parse_args()

    items = [it for it in load_eval_items(Path(args.items) if args.items else None) if it.variant in args.variants]
    if args.problems:
        items = [it for it in items if it.problem_id in args.problems]

    tutor = Tutor(args.model, load_in_4bit=args.load_in_4bit)
    out = Path(args.out)
    import torch
    import transformers

    meta = {
        "model": args.model,
        "device": tutor.device,
        "decoding": {"do_sample": False, "max_new_tokens": MAX_NEW_TOKENS},
        "torch": torch.__version__,
        "transformers": transformers.__version__,
        "python": platform.python_version(),
        "n_items": len(items),
        "conditions": args.conditions,
    }
    out.parent.mkdir(parents=True, exist_ok=True)
    meta_path = out.with_suffix(".meta.json")
    if out.exists() and meta_path.exists():
        print(f"Resuming {out}; keeping the original {meta_path}")
    else:
        meta_path.write_text(json.dumps(meta, indent=2), encoding="utf-8")
    n = run(items, args.conditions, tutor, out)
    print(f"Wrote {n} new responses to {out}")


if __name__ == "__main__":
    main()
