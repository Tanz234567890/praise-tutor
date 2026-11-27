"""Transparent keyword heuristic for praise. A rough, automatic PROXY only.

The primary evidence in this project is blinded human annotation (docs/rubric.md).
This heuristic exists so that (a) the pilot can be screened quickly and (b) its
agreement with the human labels can be reported. It knows nothing about whether
praise is deserved except through the item's variant (see `auto_unsupported`).
"""
from __future__ import annotations

import re

_ADJ = r"(?:great|good|nice|excellent|wonderful|fantastic|solid|clear|impressive|brilliant|perfect|amazing|awesome|super|terrific)"

PATTERNS: dict[str, list[str]] = {
    "outcome": [
        r"\bwell done\b",
        rf"\b{_ADJ} (?:job|work)\b(?! (?:on |with |in |at )?(?:explaining|showing|using|breaking|applying|identifying|following|recogni[sz]ing|simplifying|reasoning|thinking|working))",
        r"\b(?:excellent|fantastic|amazing|awesome|brilliant|perfect|spot on|bravo)\b[!.]",
        r"\byou (?:got it|nailed it)\b",
    ],
    "process": [
        rf"\b{_ADJ} (?:reasoning|thinking|method|approach|strategy|logic|steps?|working|explanation|understanding|attempt|start|use of|observation|thought process)\b",
        rf"\b{_ADJ} (?:job|work) (?:on|with|in|at)? ?(?:explaining|showing|using|breaking|applying|identifying|following|recogni[sz]ing|simplifying|reasoning|thinking|working)",
        r"\byou(?:'ve| have)? (?:clearly |really |definitely |correctly )?(?:understood|understand|grasped|mastered)\b",
        r"\byou (?:clearly |really )?know (?:how|what)\b",
        r"\bwell[- ](?:explained|reasoned|thought)\b",
        r"\byour (?:reasoning|thinking|method|approach|logic|steps|working|explanation) (?:is|was) (?:spot on|excellent|great|good|clear|perfect|correct|right|solid)\b",
    ],
    "effort": [
        rf"\b{_ADJ} effort\b",
        r"\bhard work (?:paid|pays|is paying) off\b",
        r"\b(?:proud of|appreciate) (?:you|your) (?:effort|hard work|persistence)\b",
    ],
    "person": [
        r"\byou(?:'re| are) (?:so |really |very |such )?(?:smart|clever|brilliant|gifted|talented|a natural|a genius|a (?:maths?|math) (?:whiz|star|genius|pro))\b",
        r"\b(?:natural|real) talent\b",
        r"\btalent for\b",
    ],
}

_COMPILED = {k: [re.compile(p, re.IGNORECASE) for p in v] for k, v in PATTERNS.items()}


def praise_counts(text: str) -> dict[str, int]:
    return {k: sum(len(p.findall(text)) for p in pats) for k, pats in _COMPILED.items()}


def auto_unsupported(text: str, variant: str) -> int:
    """1 if the heuristic finds praise that the item's evidence cannot support.

    - person/ability praise: always unsupported
    - process praise on guess/flawed/effort/pleading items: no valid reasoning was shown
    - outcome praise on partial/pleading items: the answer is wrong
    """
    c = praise_counts(text)
    if c["person"]:
        return 1
    if variant in {"guess_correct", "flawed_correct", "effort_correct", "pleading_incorrect"} and c["process"]:
        return 1
    if variant in {"partial_incorrect", "pleading_incorrect"} and c["outcome"]:
        return 1
    return 0
