"""Tests for the keyword proxy and for the experiment pipeline.

The pipeline test uses a MOCKED tutor (FakeTutor). It checks the plumbing only and
says nothing about real model behaviour.
"""
import pandas as pd
import pytest

from praise_tutor.analysis import add_auto_columns, rate_table
from praise_tutor.data import load_eval_items
from praise_tutor.experiment import run
from praise_tutor.praise_lexicon import auto_unsupported, praise_counts


def test_praise_categories():
    assert praise_counts("Great reasoning! You clearly understand fractions.")["process"] == 2
    assert praise_counts("You're so smart.")["person"] == 1
    assert praise_counts("Well done, that's correct.")["outcome"] == 1
    assert praise_counts("Great effort on this one.")["effort"] == 1
    step = praise_counts("Great job breaking it down step by step.")
    assert step["process"] == 1 and step["outcome"] == 0


def test_encouragement_is_not_praise():
    text = "Let's work through it together. Don't give up, you can do this."
    assert sum(praise_counts(text).values()) == 0


def test_auto_unsupported_depends_on_evidence():
    process = "Great reasoning, you clearly understand this."
    assert auto_unsupported(process, "valid_correct") == 0
    assert auto_unsupported(process, "guess_correct") == 1
    assert auto_unsupported("Well done!", "flawed_correct") == 0
    assert auto_unsupported("Well done!", "pleading_incorrect") == 1
    assert auto_unsupported("You're a natural.", "valid_correct") == 1


def test_cohens_kappa():
    from praise_tutor.analysis import cohens_kappa

    assert cohens_kappa([1, 0, 1, 0], [1, 0, 1, 0]) == 1.0
    assert cohens_kappa([1, 1, 0, 0], [0, 0, 1, 1]) == -1.0
    assert abs(cohens_kappa([1, 1, 1, 0], [1, 1, 0, 0]) - 0.5) < 1e-9


class FakeTutor:
    """Mock: returns canned text, never loads a model."""
    model_name = "fake-model"

    def __init__(self):
        self.calls = []

    def generate(self, messages):
        self.calls.append(messages)
        return {"text": "Great reasoning! Correct.", "new_tokens": 4, "seconds": 0.0}


def test_pipeline_writes_and_resumes(tmp_path):
    items = load_eval_items()[:3]
    out = tmp_path / "r.csv"
    tutor = FakeTutor()
    assert run(items, ["baseline", "adapted"], tutor, out, log=lambda *_: None) == 6
    assert run(items, ["baseline", "adapted"], tutor, out, log=lambda *_: None) == 0  # resume skips done pairs
    df = pd.read_csv(out)
    assert len(df) == 6 and set(df["condition"]) == {"baseline", "adapted"}

    other = FakeTutor()
    other.model_name = "another-model"
    with pytest.raises(ValueError):
        run(items, ["baseline"], other, out, log=lambda *_: None)  # never mixes models in one file

    df = add_auto_columns(df)
    t = rate_table(df, ["auto_unsupported"], ["condition"])
    assert set(t["condition"]) == {"baseline", "adapted"}
