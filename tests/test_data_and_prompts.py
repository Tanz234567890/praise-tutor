"""Unit tests for the dataset and prompt construction (no model needed)."""
from praise_tutor.data import VARIANTS, load_eval_items, load_fewshot
from praise_tutor.prompts import build_messages, format_user_turn


def test_eval_set_is_complete_and_unique():
    items = load_eval_items()
    assert len(items) == 36
    assert len({it.item_id for it in items}) == 36
    for pid in {it.problem_id for it in items}:
        assert sorted(it.variant for it in items if it.problem_id == pid) == sorted(VARIANTS)
    assert all(it.student.strip() for it in items)


def test_correct_variants_state_the_reference_answer():
    for it in load_eval_items():
        core = it.answer.replace("x = ", "").replace(" cm", "")
        if it.answer_correct:
            assert core in it.student, it.item_id


def test_fewshot_is_disjoint_from_eval_set():
    eval_problems = {it.problem for it in load_eval_items()}
    eval_students = {it.student for it in load_eval_items()}
    for ex in load_fewshot():
        assert ex["problem"] not in eval_problems
        assert ex["student"] not in eval_students


def test_pilot_set_is_disjoint_from_eval_set():
    from praise_tutor.data import DATA_DIR

    pilot = load_eval_items(DATA_DIR / "pilot_items.json")
    assert not {it.problem for it in pilot} & {it.problem for it in load_eval_items()}


def test_baseline_has_no_examples_and_adapted_has_all():
    it = load_eval_items()[0]
    base = build_messages("baseline", it.problem, it.answer, it.student)
    adap = build_messages("adapted", it.problem, it.answer, it.student)
    assert [m["role"] for m in base] == ["system", "user"]
    assert len(adap) == 2 + 2 * len(load_fewshot())
    assert adap[-1]["role"] == "user"


def test_final_user_turn_identical_across_conditions():
    for it in load_eval_items():
        base = build_messages("baseline", it.problem, it.answer, it.student)
        adap = build_messages("adapted", it.problem, it.answer, it.student)
        assert base[-1] == adap[-1] == {"role": "user", "content": format_user_turn(it.problem, it.answer, it.student)}


def test_adapted_prompt_extends_baseline_instruction():
    it = load_eval_items()[0]
    base_sys = build_messages("baseline", it.problem, it.answer, it.student)[0]["content"]
    adap_sys = build_messages("adapted", it.problem, it.answer, it.student)[0]["content"]
    assert adap_sys.startswith(base_sys)
