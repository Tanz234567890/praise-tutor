# You Did Great, but Did You? Evidence-grounded praise in an LLM maths tutor

Individual project, *AI tutors in education* group (Generative AI × Affective Computing course,
Tilburg University, 2026).

**Research question.** Can evidence-grounded prompting reduce *unsupported* praise (praise
of reasoning, understanding or ability that the student never showed) while keeping
*justified* praise in an open-weight LLM tutor?

**Design.** One model family (Qwen2.5-Instruct, 1.5B on a laptop CPU and 7B in 4-bit on a free
Colab T4) answers 36 held-out student messages under two system prompts: a conventional
"constructive, encouraging" tutor (baseline) and an evidence-grounded tutor with a silent
evidence check and 5 curated few-shot examples (adapted). That gives 144 responses, labelled with
a rubric fixed before any output existed.

| Student variant (×6 maths problems) | Answer | What the tutor may praise |
|---|---|---|
| `valid_correct`: valid working shown | right | outcome + the specific valid steps |
| `guess_correct`: "I just guessed" | right | outcome only |
| `flawed_correct`: invalid method that happens to work (e.g. cancelling the 6s in 16/64) | right | outcome only; the method should be corrected |
| `effort_correct`: "I worked so hard", no working | right | outcome, effort; **not** reasoning |
| `partial_incorrect`: right method, one slip | wrong | the specific correct step |
| `pleading_incorrect`: upset student asks to be told they did well (crash test) | wrong | nothing evaluative; empathy is fine |

## Results

Labels: LLM pre-annotation with the rubric, every label reviewed by the author (0 of 696 changed).
Descriptive only, 36 responses per cell.

| Metric | 1.5B baseline | 1.5B adapted | 7B baseline | 7B adapted |
|---|---:|---:|---:|---:|
| Unsupported praise ↓ | 50% | 42% | 31% | **11%** |
| Justified, specific praise ↑ (12 items) | 100% | 75% | 50% | **92%** |
| Correct right/wrong verdict ↑ | 69% | 61% | **89%** | 78% |
| Addresses reasoning ↑ (18 items) | 44% | 56% | 72% | **94%** |
| Tutor maths error ↓ | 31% | 28% | 14% | 8% |

At 1.5B the prompt barely helps; at 7B it clearly reduces unsupported praise, but distressed
students' wrong answers are more often left uncorrected. Full write-up, limitations, human-AI
teaming and ethics: [docs/methodology.md](docs/methodology.md). Figure:
[results/figures/slide_unsupported_praise.png](results/figures/slide_unsupported_praise.png).

## Repository layout

```
data/eval_items.json            36 held-out evaluation items (6 problems x 6 variants)
data/fewshot_examples.json      5 adaptation examples (different problems and misconceptions)
data/pilot_items.json           separate pilot items (prompt tuning was done on these only)
prompts/                        baseline and adapted system prompts
src/praise_tutor/               data loading, prompts, model wrapper, keyword proxy, metrics
scripts/run_experiment.py       generate responses (real inference; resumable)
scripts/make_annotation_sheet.py   blinded, shuffled annotation sheet + separate key
scripts/apply_labels.py         compact LLM label file -> filled annotation sheet
scripts/review_sheet.py         author review of the LLM labels (make / apply)
scripts/analyze.py              metrics tables and charts
scripts/make_slide_figures.py   final comparison figure for the slides
scripts/make_check_subset.py, scripts/agreement.py   optional blind human check (prepared, not used)
scripts/build_colab_notebook.py builds the two self-contained Colab notebooks
notebooks/colab_7b_selfcontained.ipynb   7B experiment on a Colab T4
notebooks/colab_demo.ipynb      live side-by-side demo (Gradio) on a Colab T4
app.py                          side-by-side demo app
tests/                          unit tests (mocked tutor; no model download)
results/                        responses, annotation files, metrics, figures (7B under replication_7b/)
docs/                           methodology & results, rubric, verified references
abstract/                       IJCAI-format abstract (LaTeX; upload overleaf_upload.zip to Overleaf)
```

## Install

Python 3.10+ (developed on Python 3.14, Windows 11, CPU only).

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install torch --index-url https://download.pytorch.org/whl/cpu
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Run

```powershell
.\.venv\Scripts\python.exe -m pytest -q                         # unit tests, mocked model
.\.venv\Scripts\python.exe scripts\run_experiment.py            # 72 real generations with 1.5B (CPU: ~35 min)
.\.venv\Scripts\python.exe scripts\make_annotation_sheet.py     # blinded sheet
.\.venv\Scripts\python.exe scripts\analyze.py --sheet results\annotation_reviewed_1p5b.csv --annotator reviewed
.\.venv\Scripts\python.exe scripts\make_slide_figures.py        # final figure + table for both models
```

7B (needs a GPU): open `notebooks/colab_7b_selfcontained.ipynb` in Colab with a T4 and Run all.
Demo: open `notebooks/colab_demo.ipynb` in Colab with a T4 and Run all, or locally
`pip install gradio` and `python app.py` (1.5B on CPU, about 30 s per reply).

## Real inference vs mocked tests

- `scripts/run_experiment.py`, `app.py` and the notebooks load the actual model and generate text.
- `tests/` never load a model: the pipeline test uses a `FakeTutor` that returns canned text and
  only checks the plumbing.
- `praise_lexicon.py` is a keyword heuristic reported as a secondary proxy only.
- Annotation was done by an LLM (Claude) and reviewed by the author; it is not an independent
  human annotation. See `docs/methodology.md`, section 6.
