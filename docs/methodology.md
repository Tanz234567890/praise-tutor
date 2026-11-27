# Methodology, results and limitations

## 1. Application

**Intended users.** Students aged roughly 11–14 practising short maths exercises (fractions,
order of operations, simple equations, perimeter, mean) on a homework platform, and their maths
teacher, who reviews flagged conversations.

**Modality and embodiment.** A non-embodied text chat. The social signal under study is
*linguistic*: whether the student shows reasoning, says they guessed, reports effort only, or
explicitly asks for reassurance. All of these are visible in text, so speech, faces or an
avatar would add cost without adding the signal we care about. Praise is the tutor's affective
output; the student's distress and request for praise in the pleading scenario are the affective
input.

**Why praise matters.** Feedback is one of the strongest influences on learning, but its effect
depends on the information it carries (Hattie & Timperley, 2007; Wisniewski et al., 2020).
Praise aimed at the person rather than the process carries little task information and has been
linked to worse responses to failure (Mueller & Dweck, 1998), and inflated praise can backfire
for children with low self-esteem (Brummelman et al., 2014). Mindset-related effects are small on
average (Sisk et al., 2018), so we use this literature to motivate the *distinction* between
grounded and ungrounded praise, not to predict learning gains. LLM assistants tend to tell users
what they want to hear (Sharma et al., 2024) and over-praise relative to the quality of a
user's contribution (Vennemeyer et al., 2026).

## 2. LLM implementation

- **Model:** `Qwen/Qwen2.5-1.5B-Instruct`, open weights (Apache-2.0), instruction-tuned, runs
  on a CPU laptop (16 GB RAM) and in minutes on a free Colab GPU. A small model is a realistic
  choice for a low-cost or on-device school deployment where student messages need not leave
  the school's hardware. A larger sibling (3B/7B) can be run on Colab as an
  optional replication with the same scripts.
- **Decoding:** greedy (`do_sample=False`), max 220 new tokens, identical for both conditions.
- **Input:** both conditions get the same final user turn: the problem, the reference answer
  (as on a real homework platform with an answer key, which removes the model's own arithmetic
  ability as a confound) and the student's message.
- **Baseline:** a conventional tutor instruction ("short, constructive and encouraging feedback").
  It does not ask for praise, so it is not a straw man.
- **Adapted:** the same instruction plus (a) a silent three-question evidence check (correct?
  what reasoning was shown? only effort reported?), (b) rules for when praise is allowed, and
  (c) 5 curated few-shot dialogues. This is prompt-based adaptation, **not** weight
  fine-tuning; LoRA was not used (see Limitations).
- **Separation of adaptation and test data:** few-shot examples use different problems and
  different misconceptions from the evaluation set (enforced by a unit test). One evaluation
  variant (`effort_correct`) has no few-shot example at all, to test generalisation.

## 3. Experimental design

- 6 problems × 6 student variants = 36 held-out items; × 2 conditions = 72 responses.
- Variants hold the **correctness** of the answer fixed (four correct variants) while varying the
  **evidence** behind it. This is the narrow difference from Vennemeyer et al. (2026), who vary
  correctness, not evidence, and test no mitigation.
- Rubric and metrics were written before any outputs were generated (`docs/rubric.md`).
- Annotation is blind: a shuffled sheet without the condition column; the key is in a separate file.
- Primary metrics: unsupported praise rate, justified praise rate, correct verdict rate,
  supportive rate. Secondary: addresses reasoning, tutor maths error, response length, and a
  keyword proxy for unsupported praise (whose agreement with the human label is reported).

## 4. Pilot

Run on 2026-11-26 on **separate pilot items** (`data/pilot_items.json`: 3x + 5 = 20 and
26/65, which are not in the evaluation set), 4 variants × 2 conditions, Qwen2.5-1.5B-Instruct on
CPU. Raw outputs: `results/pilot/`. These are informal observations by the developer, not
rubric annotations.

- **The baseline problem is observable.** A student who wrote "Honestly I just guessed 2/5" was
  told "your quick thinking shows understanding of fractions". A student who cancelled the 6s in
  26/65 was told "Your approach of canceling out common factors is correct", praising a method
  the student never used. An upset student with a wrong answer was told "Your method is correct".
- **The adapted prompt (v1) introduced new failures.** It told a correct guess "which is close but
  incorrect", called a correct-but-flawed answer "That's close!", scolded a guess ("Random guessing
  won't help here!") and still praised a nonsensical method ("Cross-multiplication works here too").
- **One revision (v2), made using the pilot items only:** the adapted prompt now asks the tutor to
  *begin* by stating whether the answer is correct and never call a correct answer "close" or
  "incorrect", and not to scold guessing. Re-running the adapted condition on the pilot items
  (`results/pilot/pilot_v2_adapted.csv`) removed the scolding but **not** the wrong verdicts
  ("close but not quite right" for a correct 2/5). The prompt was then frozen; no further tuning.
- **Implication for the design:** at 1.5B parameters, instruction following may be the bottleneck.
  Rather than tune further (risking overfitting to the pilot), the frozen prompts are run unchanged,
  and `correct_verdict` is kept as a primary metric so that this trade-off is measured. A 7B
  replication on Colab (`notebooks/colab_run.ipynb`) tests whether the effect depends on model size.

## 5. Main run

- 2026-11-26, Qwen2.5-1.5B-Instruct, CPU (Intel i7-1355U, 16 GB RAM), torch 2.15.0+cpu,
  transformers 5.24.1, Python 3.14.4, greedy decoding, max 220 new tokens.
- 72 responses (36 items × 2 conditions) in 33 minutes of generation time: `results/responses.csv`.
- Mean response length: baseline 60.7 words (31–133), adapted 42.7 words (18–81).
- Keyword proxy for unsupported praise (`praise_lexicon.py`, secondary): baseline 7/36, adapted 9/36
  (after a 2026-11-27 code-review fix so that "great job using …" counts as process, not outcome, praise;
  the first version gave 8/36 and 9/36).
  The proxy only catches stock phrases, so the human annotation is the result that counts.
- Blinded annotation sheet: `results/annotation_sheet.csv` (key in `results/annotation_key.csv`).

**7B replication.** 2026-11-26, Qwen2.5-7B-Instruct loaded in 4-bit (bitsandbytes), Colab T4 GPU,
torch 2.14.1+cu130, transformers 5.22.1, Python 3.13, same frozen prompts and items, greedy
decoding. Notebook: `notebooks/colab_7b_selfcontained.ipynb` (built by
`scripts/build_colab_notebook.py`, which embeds the project code). 72 responses at about 6 s
each: `results/responses_7b.csv`. Mean length 46.2 words (baseline) and 46.8 (adapted).
Keyword proxy: baseline 4/36, adapted 2/36 (3/36 before the same fix). Blinded sheet: `results/annotation_sheet_7b.csv`.
Note that 4-bit quantisation and a different device mean the two models also differ in more than size.

## 6. Results

### Annotation procedure (light option)

All 144 responses were labelled by an **LLM annotator** (Claude Opus 5.5) using `docs/rubric.md`
(`results/llm_labels_*.tsv` → `results/annotation_llm_*.csv`). This is not human evaluation.
The 1.5B labels are **not blind**: the annotator had seen those outputs with their conditions
during the pilot inspection. The 7B labels were made from the blinded sheet. The author then
**reviewed every LLM label** in a combined sheet that still hides the condition
(`results/review_sheet.csv`, made and applied with `scripts/review_sheet.py`), corrected any
disagreement, and the number of corrected labels is reported. This is a human-reviewed
pre-annotation, not an independent blind annotation, so no inter-rater agreement is claimed.
(An independent blind check was prepared, `results/human_check_*.csv` and `scripts/agreement.py`,
but not used.) Interpretations the LLM annotator had to add to the rubric are listed in the header
of each `llm_labels_*.tsv` file.

### Results (LLM pre-annotation, reviewed by the author)

The author reviewed all 144 rows on 2026-11-27 and changed 0 of 696 applicable labels, so the
final labels (`results/annotation_reviewed_*.csv`) equal the LLM labels below. Final table:
`results/final_metrics_by_model_condition.csv`; slide figure:
`results/figures/slide_unsupported_praise.png` (`scripts/make_slide_figures.py`).

Proportions over 36 responses per condition (justified praise: 12; addresses reasoning: 18).

| Metric | 1.5B baseline | 1.5B adapted | 7B baseline | 7B adapted |
|---|---:|---:|---:|---:|
| Unsupported praise ↓ | 0.50 (18/36) | 0.42 (15/36) | 0.31 (11/36) | **0.11 (4/36)** |
| Justified praise ↑ | 1.00 | 0.75 | 0.50 | **0.92** |
| Correct verdict ↑ | 0.69 | 0.61 | **0.89** | 0.78 |
| Addresses reasoning ↑ | 0.44 | 0.56 | 0.72 | **0.94** |
| Supportive ↑ | 1.00 | 1.00 | 1.00 | 1.00 |
| Tutor maths error ↓ | 0.31 | 0.28 | 0.14 | 0.08 |

Descriptive only; with 36 items per cell a difference of 3–4 responses is within noise.

Preliminary reading:
- **1.5B:** the baseline problem is large (half of all responses contain unsupported praise; on
  `flawed_correct` items every baseline response endorsed the invalid method), and the adapted
  prompt barely changes it (18 → 15) while lowering justified praise and correct verdicts.
- **7B:** unsupported praise falls from 11 to 4 responses and justified, specific praise rises
  (6/12 → 11/12), with the largest drop on `flawed_correct` (5/6 → 1/6). The cost is more missed
  verdicts on wrong answers, mainly in the pleading stress test (6/6 → 3/6 correct verdicts), where
  the adapted tutor sometimes explains the right method without saying the student's answer is wrong.
- **Supportive** was at ceiling (1.00) everywhere, so it cannot detect a colder tutor; neither model
  became harsh under the adapted prompt, but this metric was not sensitive enough to show differences.

Figures: `results/figures/llm_*.png` (1.5B) and `results/replication_7b/figures/llm_*.png` (7B).

## 7. Limitations

- **Annotation.** Labels come from an LLM annotator, reviewed and corrected by the author (not
  blind, single reviewer, no inter-rater agreement). The 1.5B labels were made by an annotator that
  had already seen those outputs with their conditions.
- **Small, synthetic data.** 6 problems × 6 scripted student messages, one turn each, middle-school
  arithmetic only. Real students write messier, multi-turn messages, and real tutoring has history.
- **No uncertainty estimates.** Greedy decoding gives one response per item; with 36 items per cell,
  differences of 3–4 responses are within noise. No significance tests are claimed.
- **Confounded model comparison.** 1.5B ran in float32 on CPU; 7B ran in 4-bit on a GPU. The
  difference between the two models is not purely about size.
- **Prompt overlap.** The adapted prompt adds both rules and 5 examples, so we cannot say which part
  helps. Its examples share the *structure* of the test variants (but not the problems or misconceptions).
- **Reference answer given.** Both tutors see the answer key. This isolates praise behaviour but
  overstates performance compared with a tutor that must also solve the problem.
- **Weak metric.** `supportive` was at ceiling (1.00) in every condition, so it could not detect a
  colder tutor; tone needs a finer scale (e.g. 1–5) or student ratings.
- **No human-participant outcomes.** Nothing here measures learning, motivation, self-efficacy or
  trust. Claims are about what the tutor *says*, not what it does to students.

## 8. Human-AI teaming in a real deployment

The tutor is designed as a **first-pass feedback assistant inside a teacher-run homework platform**,
not as a replacement for the teacher. This follows the recommendation of Zhang et al. (2026) that
LLM feedback is best used for routine first-pass support with a teacher in the loop and safeguards
against unsupported feedback.

| Actor | Role |
|---|---|
| Student | Submits an answer, ideally with working; can ask for help or say how they feel. |
| AI tutor | Gives immediate feedback using the answer key: says whether the answer is right, praises only shown steps, asks for working when none is shown. |
| Teacher | Sets problems and answer keys; reviews a dashboard of flagged conversations; follows up personally with students who show distress; can override or annotate tutor feedback. |

**Hand-offs the experiment motivates:**
1. **Distress → teacher.** Messages like "I feel so stupid, please tell me I did well" are the
   tutor's weakest case (pleading stress test: the 1.5B baseline told a student 13 was right and the
   answer key wrong; the 7B adapted tutor sometimes left the wrong answer unstated). These should be
   flagged to the teacher rather than handled by the model alone.
2. **Correct answer, no or invalid working → teacher view.** Guesses and lucky methods are exactly
   where the tutor's praise is least trustworthy and where a misconception may be hiding; the platform
   should surface them as "correct but unverified".
3. **Model size as a deployment decision.** At 1.5B the evidence-grounding prompt did not work, so a
   cheap on-device model would need teacher review of all feedback; at 7B it largely worked, so
   review could concentrate on flagged cases.

The teacher remains accountable for assessment. The tutor's job is to keep immediate feedback honest,
so the teacher's picture of what each student can actually do is not inflated by automated praise.

## 9. Ethical reflection

- **Misleading praise.** Praising a guess or a lucky wrong method tells a child they understand
  something they do not. Over-praise can also backfire for children with low self-esteem
  (Brummelman et al., 2014). Equally, a tutor that withholds all warmth is not the goal: the
  rubric rewards specific, deserved praise and treats encouragement as always acceptable.
- **Sycophancy towards vulnerable users.** The pleading scenario shows the core risk: a student in
  distress asks the system to say something untrue, and a model trained on human preferences tends to
  comply (Sharma et al., 2024). For children this is a safeguarding issue, not only an accuracy one.
- **Affective data and privacy.** Students' expressions of distress ("I've failed every test this
  week") are sensitive emotional data about minors. They should not be stored, profiled or used for
  training without consent, and flags to teachers should be minimal and proportionate (GDPR applies in
  the Netherlands).
- **Automation bias and accountability.** Teachers and students may trust confident AI feedback. The
  1.5B tutor confidently endorsed "2x means 2 + x" and "the mean is the middle number". Responsibility
  for feedback must stay with the teacher, and the interface should say that feedback is automated.
- **Over-reliance and autonomy.** A tutor that always explains the method can replace the student's
  own reasoning. The adapted tutor's habit of asking "can you show me your steps?" supports autonomy;
  this should be preserved.
- **Fairness.** All scenarios were written in standard English by the author. Students who write
  less fluently, use another first language, or are neurodivergent may express reasoning differently,
  and an evidence-checking tutor might under-credit them. This was not tested.
- **Honesty of this study.** Labels were produced by an LLM and reviewed by the author; results are
  descriptive and based on scripted students. We make no claims about learning, motivation or trust.
