"""Build notebooks/colab_7b_selfcontained.ipynb: a Colab notebook that carries the project
code inside itself, so nothing needs to be uploaded by hand. Results are copied to
Google Drive (MyDrive/praise-tutor-7b/) at the end.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INCLUDE = ["src", "scripts", "data", "prompts", "tests"]


def code(src: str) -> dict:
    return {"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": src.splitlines(keepends=True)}


def md(src: str) -> dict:
    return {"cell_type": "markdown", "metadata": {}, "source": src.splitlines(keepends=True)}


def main() -> None:
    files = {"app.py": (ROOT / "app.py").read_text(encoding="utf-8")}
    for d in INCLUDE:
        for p in sorted((ROOT / d).rglob("*")):
            if p.is_file() and "__pycache__" not in p.parts and p.suffix in {".py", ".json", ".txt"}:
                files[p.relative_to(ROOT).as_posix()] = p.read_text(encoding="utf-8")
    write_files = code(
        "import json, os, pathlib\n"
        f"FILES = json.loads({json.dumps(json.dumps(files, ensure_ascii=False))})\n"
        "root = pathlib.Path('/content/praise-tutor')\n"
        "for rel, text in FILES.items():\n"
        "    p = root / rel\n"
        "    p.parent.mkdir(parents=True, exist_ok=True)\n"
        "    p.write_text(text, encoding='utf-8')\n"
        "os.chdir(root)\n"
        "print(len(FILES), 'files written to', root)\n"
    )
    meta = {"accelerator": "GPU", "colab": {"gpuType": "T4"},
            "kernelspec": {"display_name": "Python 3", "name": "python3"}, "language_info": {"name": "python"}}

    demo = {
        "cells": [
            md("# Live demo: baseline vs evidence-grounded tutor (Qwen2.5-7B, T4 GPU)\n\n"
               "`Runtime > Change runtime type > T4 GPU`, then `Runtime > Run all`. The last cell shows the app "
               "inside this notebook (first start downloads the model, about 5-10 minutes). Pick an example and press "
               "the button: both tutors answer the same student message. Real model inference."),
            write_files,
            code("!pip install -q bitsandbytes gradio"),
            code("import sys, runpy\n"
                 "sys.argv = ['app.py', '--model', 'Qwen/Qwen2.5-7B-Instruct', '--load-in-4bit']\n"
                 "runpy.run_path('app.py', run_name='__main__')"),
        ],
        "metadata": meta, "nbformat": 4, "nbformat_minor": 0,
    }
    demo_out = ROOT / "notebooks" / "colab_demo.ipynb"
    demo_out.write_text(json.dumps(demo, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"demo notebook -> {demo_out} ({demo_out.stat().st_size // 1024} KB)")

    cells = [
        md(
            "# Evidence-grounded praise tutor: Qwen2.5-7B replication (T4 GPU)\n\n"
            "Self-contained: the first code cell writes the project files. Real model inference, greedy decoding, "
            "7B loaded in 4-bit. Results are copied to `MyDrive/praise-tutor-7b/` in your Google Drive.\n\n"
            "Before running: `Runtime > Change runtime type > T4 GPU`."
        ),
        code("!nvidia-smi --query-gpu=name,memory.total --format=csv"),
        code(
            "import json, os, pathlib\n"
            f"FILES = json.loads({json.dumps(json.dumps(files, ensure_ascii=False))})\n"
            "root = pathlib.Path('/content/praise-tutor')\n"
            "for rel, text in FILES.items():\n"
            "    p = root / rel\n"
            "    p.parent.mkdir(parents=True, exist_ok=True)\n"
            "    p.write_text(text, encoding='utf-8')\n"
            "os.chdir(root)\n"
            "print(len(FILES), 'files written to', root)\n"
        ),
        code("!pip install -q bitsandbytes\n!python -m pytest -q"),
        code("!python scripts/run_experiment.py --model Qwen/Qwen2.5-7B-Instruct --load-in-4bit --out results/responses_7b.csv"),
        code(
            "!python scripts/analyze.py --responses results/responses_7b.csv --outdir results/replication_7b --sheet none --key none\n"
            "!python scripts/make_annotation_sheet.py --responses results/responses_7b.csv "
            "--sheet results/annotation_sheet_7b.csv --key results/annotation_key_7b.csv --seed 8"
        ),
        code(
            "from google.colab import drive\n"
            "drive.mount('/content/drive')\n"
            "!mkdir -p /content/drive/MyDrive/praise-tutor-7b\n"
            "!cp -r results/responses_7b.csv results/responses_7b.meta.json results/annotation_sheet_7b.csv "
            "results/annotation_key_7b.csv results/replication_7b /content/drive/MyDrive/praise-tutor-7b/\n"
            "!ls -R /content/drive/MyDrive/praise-tutor-7b"
        ),
    ]
    nb = {
        "cells": cells,
        "metadata": {"accelerator": "GPU", "colab": {"gpuType": "T4"},
                     "kernelspec": {"display_name": "Python 3", "name": "python3"}, "language_info": {"name": "python"}},
        "nbformat": 4,
        "nbformat_minor": 0,
    }
    out = ROOT / "notebooks" / "colab_7b_selfcontained.ipynb"
    out.write_text(json.dumps(nb, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"{len(files)} files embedded -> {out} ({out.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
