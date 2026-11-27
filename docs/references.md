# References and literature check

Checked on 2026-11-26 through web searches and, where marked, by reading the paper's
own text. **Verified** means the bibliographic details (authors, year, venue, DOI/arXiv
ID) were confirmed from the publisher, arXiv or a PubMed/repository record. The
"Used for" column says which claims each source is allowed to support in this project.

## Core references (cite these)

| # | Reference | Status | Used for |
|---|---|---|---|
| 1 | Hattie, J., & Timperley, H. (2007). The power of feedback. *Review of Educational Research, 77*(1), 81–112. https://doi.org/10.3102/003465430298487 | Verified | Feedback model; praise directed at the "self" level carries little task information |
| 2 | Wisniewski, B., Zierer, K., & Hattie, J. (2020). The power of feedback revisited: A meta-analysis of educational feedback research. *Frontiers in Psychology, 10*, 3087. https://doi.org/10.3389/fpsyg.2019.03087 | Verified (abstract) | Meta-analysis of 435 studies: feedback effect d = 0.48, effect depends on information content; praise has low average effects while corrective feedback is highly effective |
| 3 | Mueller, C. M., & Dweck, C. S. (1998). Praise for intelligence can undermine children's motivation and performance. *Journal of Personality and Social Psychology, 75*(1), 33–52. https://doi.org/10.1037/0022-3514.75.1.33 | Verified | Distinction between person/ability praise and process/effort praise |
| 4 | Brummelman, E., Thomaes, S., Orobio de Castro, B., Overbeek, G., & Bushman, B. J. (2014). "That's not just beautiful—that's incredibly beautiful!": The adverse impact of inflated praise on children with low self-esteem. *Psychological Science, 25*(3), 728–735. https://doi.org/10.1177/0956797613514251 | Verified | Inflated praise can backfire for low-self-esteem children (motivates the "pleading student" scenario) |
| 5 | Sisk, V. F., Burgoyne, A. P., Sun, J., Butler, J. L., & Macnamara, B. N. (2018). To what extent and under which circumstances are growth mind-sets important to academic achievement? Two meta-analyses. *Psychological Science, 29*(4), 549–571. https://doi.org/10.1177/0956797617739704 | Verified (abstract) | Caveat: mindset-related effects are weak on average; do not overstate Mueller & Dweck |
| 6 | Sharma, M., Tong, M., Korbak, T., et al. (2024). Towards understanding sycophancy in language models. *ICLR 2024*. arXiv:2310.13548 | Verified | LLM assistants tell users what they want to hear; linked to preference training |
| 7 | Vennemeyer, D., Duong, P. A., Ye, M., Huang, R., & Jiang, T. (2026). Sycophantic praise: Evaluating excessive praise in language models. arXiv:2606.07441 (preprint) | Verified, full text partly read | **Closest prior work** (see below) |
| 8 | Kasneci, E., & Kasneci, G. (2026). Sycophancy is an educational safety risk: Why LLM tutors need sycophancy benchmarks. arXiv:2605.14604 (preprint) | Verified, full text partly read | LLM tutors validating misconceptions under social pressure |
| 9 | Thomas, D. R., Borchers, C., Koedinger, K. R., et al. (2025). Leveraging LLMs to assess tutor moves in real-life dialogues: A feasibility study. *EC-TEL 2025*, 268–273. arXiv:2506.17410 | Verified (abstract) | "Effective praise" is a recognised, assessable tutor move (process-focused, sincere, specific) |
| 10 | Dai, W., Lin, J., Jin, H., Li, T., Tsai, Y.-S., Gašević, D., & Chen, G. (2023). Can large language models provide feedback to students? A case study on ChatGPT. *IEEE ICALT 2023*, 323–325. https://doi.org/10.1109/ICALT58122.2023.00100 | Verified (abstract) | Early evidence that LLMs produce fluent, detailed student feedback |

Optional / background:

| Reference | Status | Note |
|---|---|---|
| Zhang et al. (2026). Boundary conditions for LLM-generated feedback in primary writing: An educator-aligned evaluation and design considerations. *Computers, 15*(6), 393. https://doi.org/10.3390/computers15060393 | Verified (abstract) | Educators found GPT-4 Turbo writing feedback generic and sometimes misaligned with the draft; recommends teacher-in-the-loop safeguards against "unsupported feedback". Writing, not maths; useful for the human-AI teaming slide. |
| Hirunyasiri, D., Thomas, D. R., Lin, J., Koedinger, K. R., & Aleven, V. (2023). Comparative analysis of GPT-4 and human graders in evaluating praise given to students in synthetic dialogues. arXiv:2307.02018 | Verified (abstract) | GPT-4 judges *human tutors'* praise; struggled with "sincerity". |
| Arvin, C. (2025). "Check my work?": Measuring sycophancy in a simulated educational context. arXiv:2506.10297 | Found, not read | Reports sycophancy bias stronger in smaller models. Read before citing. |

**Name note:** the original brainstorm called reference 9 "Thomas et al." It is indeed first-authored
by Danielle R. Thomas. The 2026 MDPI paper's first author is Zhang (six authors).

## What the closest work already did, and what this project adds

| Work | Setting | What varies | Mitigation tested? | Evaluation |
|---|---|---|---|---|
| Vennemeyer et al. 2026 (SyPr) | General chat, benchmark items (GSM8K, MMLU), personas | Answer **correctness** (right/wrong) × persona ability | **No**, measurement only | Human + fitted metric + LLM judge; GPT-5.4, Claude Sonnet 4.6, Qwen3-30B, DeepSeek |
| Kasneci & Kasneci 2026 | Tutoring, 6 subjects | Social pressure type × student confidence | An instruction is part of the design; effect not established in what we read | 2 LLM judges + human adjudication; GPT-5.2, Claude Sonnet 4.5 |
| Thomas et al. 2025; Hirunyasiri et al. 2023 | Real/synthetic human tutoring | — | No | LLM **judges** human tutors' praise |
| **This project** | Middle-school maths tutoring, one student turn | **Evidence behind the answer** with correctness held fixed (valid reasoning / guess / flawed reasoning / effort claim only), plus partial reasoning and a pleading student | **Yes**: baseline vs evidence-grounded few-shot prompt | Blinded human annotation with a pre-defined rubric; small open-weight model |

The narrow contribution is therefore: *when a student's answer is correct, does a small LLM tutor
praise reasoning the student never showed, and does an evidence-grounded prompt reduce that
without removing deserved praise?* We do **not** claim to be the first to study excessive LLM
praise (Vennemeyer et al. 2026 do that at scale), and we make no claims about learning,
motivation or trust, which would need human participants.

## Limits of this check

- Full texts were not read for references 2, 5, 9 and 10; claims attributed to them are kept
  to what their abstracts state.
- The ACM page for "Educational Sycophancy in Multi-Turn Student Interactions with LLMs"
  returned HTTP 403. The title matches a 2026 Princeton senior thesis; it is not cited.
- The search was limited to a handful of queries, so unseen closely related work may exist.
