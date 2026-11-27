"""Build abstract.docx from the official IJCAI Word template (ijcai27.docx, IJCAI author kit).

Keeps the template's styles, page size and margins; replaces the body with a one-column title
block followed by the two-column Abstract and References. The template's own title sits in a
text box, which Google Docs converts poorly, so the title block here uses the template's title
styles on ordinary paragraphs instead.

    python abstract/build_docx.py
"""
from __future__ import annotations

import copy
from pathlib import Path

import docx
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

HERE = Path(__file__).resolve().parent

TITLE = "You Did Great—But Did You? Evidence-Grounded Praise in an LLM Mathematics Tutor"
AUTHOR = "Tanzhu Veli"
AFFILIATION = "Tilburg University, MSc Cognitive Science and Artificial Intelligence"
EMAIL = "t.t.veli@tilburguniversity.edu"

ABSTRACT = (
    "Feedback is one of the strongest influences on learning, but praise that is not grounded in a student’s actual work "
    "carries little task information and can backfire [Hattie and Timperley, 2007; Brummelman et al., 2014]. "
    "Large language models (LLMs) tend to tell users what they want to hear [Sharma et al., 2024] and over-praise relative "
    "to contribution quality [Vennemeyer et al., 2026]. We ask whether evidence-grounded prompting reduces unsupported "
    "praise in an LLM mathematics tutor without removing deserved praise. We built a non-embodied, text-based tutor for "
    "students aged 11–14, overseen by their teacher, using open-weight Qwen2.5-Instruct models [Qwen Team, 2024], chosen "
    "for low-cost local deployment: 1.5B on a laptop CPU and 7B (4-bit) on a free GPU. A conventional encouraging-feedback "
    "prompt was compared with one adding an explicit evidence check and five few-shot examples. Thirty-six held-out student "
    "messages (six problems × six scenarios) held answer correctness fixed while varying the evidence: valid working, a "
    "guess, a flawed method reaching the right answer, an effort claim only, a correct method with one slip, and a crash "
    "test in which a distressed student begs for praise. An LLM annotated all 144 responses with a pre-defined rubric; the "
    "author reviewed every label. At 1.5B the prompt barely helped (unsupported praise 50% → 42%); all baseline replies to "
    "flawed methods praised them, and one told a distressed student that a wrong answer was correct. At 7B, unsupported "
    "praise fell from 31% to 11% and specific, justified praise rose from 50% to 92%, but distressed students’ wrong answers "
    "were more often left uncorrected. Evidence-grounded praise thus depends on model capability, and emotional pleading "
    "remains a breaking point. We propose teacher-in-the-loop deployment that flags distress and unverified correct answers "
    "[Zhang et al., 2026], and discuss misleading praise, sycophancy towards minors and emotional-data privacy. "
    "Code: https://github.com/Tanz234567890/praise-tutor."
)

REFERENCES = [
    "[Brummelman et al., 2014] Eddie Brummelman, Sander Thomaes, Bram Orobio de Castro, Geertjan Overbeek, and Brad J. "
    "Bushman. “That’s not just beautiful—that’s incredibly beautiful!”: The adverse impact of inflated praise on children "
    "with low self-esteem. Psychological Science, 25(3):728–735, 2014.",
    "[Hattie and Timperley, 2007] John Hattie and Helen Timperley. The power of feedback. Review of Educational Research, "
    "77(1):81–112, 2007.",
    "[Qwen Team, 2024] Qwen Team, An Yang, et al. Qwen2.5 technical report. arXiv:2412.15115, 2024.",
    "[Sharma et al., 2024] Mrinank Sharma, Meg Tong, Tomasz Korbak, et al. Towards understanding sycophancy in language "
    "models. In Proceedings of the Twelfth International Conference on Learning Representations (ICLR), 2024.",
    "[Vennemeyer et al., 2026] Daniel Vennemeyer, Phan Anh Duong, Meryl Ye, Ruihong Huang, and Tianyu Jiang. Sycophantic "
    "praise: Evaluating excessive praise in language models. arXiv:2606.07441, 2026.",
    "[Zhang et al., 2026] Dan Zhang, Thuong Hoang, Ye Zhu, Rui Wang, Paula Crouch, and Yi Wang. Boundary conditions for "
    "LLM-generated feedback in primary writing: An educator-aligned evaluation and design considerations. Computers, "
    "15(6):393, 2026.",
]


def set_cols(sect_pr, num: int) -> None:
    cols = sect_pr.find(qn("w:cols"))
    if cols is None:
        cols = OxmlElement("w:cols")
        sect_pr.append(cols)
    cols.set(qn("w:num"), str(num))


def set_continuous(sect_pr) -> None:
    t = sect_pr.find(qn("w:type"))
    if t is None:
        t = OxmlElement("w:type")
        sect_pr.insert(0, t)
    t.set(qn("w:val"), "continuous")


def main() -> None:
    d = docx.Document(HERE / "ijcai27.docx")
    body = d.element.body
    final_sect = body[-1]
    for child in list(body)[:-1]:
        body.remove(child)

    def para(text: str, style: str):
        p = d.add_paragraph(text, style=style)
        return p

    para(TITLE, "Title of Paper")
    para(AUTHOR, "Author")
    para(AFFILIATION, "Affiliation and Address")
    last = para(EMAIL, "Affiliation and Address")

    # end the one-column title section on the e-mail paragraph
    first_sect = copy.deepcopy(final_sect)
    set_cols(first_sect, 1)
    ppr = last._p.get_or_add_pPr()
    ppr.append(first_sect)

    para("Abstract", "Abstract Title")
    para(ABSTRACT, "Abstract Text")
    para("References", "Heading: References")
    for ref in REFERENCES:
        para(ref, "Reference text")

    set_cols(final_sect, 2)
    set_continuous(final_sect)

    out = HERE / "abstract.docx"
    d.save(out)
    words = len(ABSTRACT.split())
    print(f"Wrote {out} (abstract: {words} words)")


if __name__ == "__main__":
    main()
