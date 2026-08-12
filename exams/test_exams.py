"""End-to-end checks for both practice exams.

Runs the Streamlit apps headlessly with `streamlit.testing`, plus content
checks on both question banks.

    python -m pytest exams/test_exams.py        (or just: python exams/test_exams.py)
"""

from __future__ import annotations

import collections
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from streamlit.testing.v1 import AppTest  # noqa: E402

import bio202_bank  # noqa: E402
import psy230_bank  # noqa: E402
from exam_engine import select_balanced, validate_bank  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))


# ---------------------------------------------------------------------------
# Bank content
# ---------------------------------------------------------------------------


def test_psy230_bank_is_valid_across_many_seeds():
    for seed in range(300):
        bank = psy230_bank.build_bank(random.Random(seed))
        assert not validate_bank(bank), validate_bank(bank)[:5]
        for q in bank:
            assert len(q["options"]) == 4, (seed, q["question"], q["options"])
            assert q["hint"] and q["explanation"]


def test_bio202_bank_is_valid():
    bank = bio202_bank.build_bank(random.Random(0))
    assert not validate_bank(bank)
    assert len(bank) >= 75
    stems = collections.Counter(q["question"] for q in bank)
    assert not [s for s, n in stems.items() if n > 1], "duplicate question stems"
    for q in bank:
        assert len(q["options"]) == 4
        assert q["hint"] and q["explanation"]


def test_selection_is_balanced_and_sized():
    rng = random.Random(11)
    psy = select_balanced(psy230_bank.build_bank(rng), 30, rng)
    assert len(psy) == 30
    assert set(collections.Counter(q["topic"] for q in psy).values()) == {6}

    bio = select_balanced(bio202_bank.build_bank(rng), 75, rng)
    assert len(bio) == 75
    counts = collections.Counter(q["topic"] for q in bio)
    assert len(counts) == 4 and max(counts.values()) - min(counts.values()) <= 1


def test_psy230_numbers_change_between_attempts():
    """Two different seeds must not produce identical computational stems."""
    a = {q["question"] for q in psy230_bank.build_bank(random.Random(1))}
    b = {q["question"] for q in psy230_bank.build_bank(random.Random(2))}
    assert len(a - b) >= 10, "attempts look too similar"


# ---------------------------------------------------------------------------
# Streamlit apps
# ---------------------------------------------------------------------------


def _run_full_exam(script: str, state_key: str, expected_questions: int, points: int):
    at = AppTest.from_file(os.path.join(HERE, script), default_timeout=180).run()
    assert not at.exception

    # Start screen -> begin the exam
    at.button[0].click().run()
    assert not at.exception

    # Answer every question correctly by jumping through each one.
    state = at.session_state[state_key]
    questions = state["questions"]
    assert len(questions) == expected_questions

    for i, q in enumerate(questions):
        state["index"] = i
        at.run()
        assert not at.exception
        at.radio[0].set_value(q["answer"]).run()
        assert not at.exception

    # Finish -> review gate should report nothing unanswered -> grade
    state["phase"] = "review"
    at.run()
    assert not at.exception
    assert at.success, "review gate should confirm all questions are answered"

    grade = [b for b in at.button if "Grade" in b.label][0]
    grade.click().run()
    assert not at.exception

    total = expected_questions * points
    metrics = {m.label: m.value for m in at.metric}
    assert metrics["Score"] == f"{total} / {total}", metrics
    assert metrics["Correct"] == f"{expected_questions} / {expected_questions}", metrics
    assert metrics["Percent"] == "100.0%", metrics
    return at


def test_psy230_app_runs_and_grades_perfect_score():
    _run_full_exam("psy230_practice_exam.py", "exam_psy230", 30, 5)


def test_bio202_app_runs_and_grades_perfect_score():
    _run_full_exam("bio202_practice_exam.py", "exam_bio202", 75, 2)


def test_wrong_answers_are_scored_as_incorrect():
    at = AppTest.from_file(
        os.path.join(HERE, "psy230_practice_exam.py"), default_timeout=120
    ).run()
    at.button[0].click().run()
    state = at.session_state["exam_psy230"]
    questions = state["questions"]

    for i, q in enumerate(questions):
        state["index"] = i
        at.run()
        wrong = [o for o in q["options"] if o != q["answer"]][0]
        # Answer the first 10 correctly, the rest wrong.
        at.radio[0].set_value(q["answer"] if i < 10 else wrong).run()

    state["phase"] = "results"
    at.run()
    assert not at.exception
    metrics = {m.label: m.value for m in at.metric}
    assert metrics["Score"] == "50 / 150", metrics
    assert metrics["Percent"] == "33.3%", metrics


if __name__ == "__main__":
    failures = 0
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            try:
                fn()
                print(f"PASS  {name}")
            except Exception as exc:  # noqa: BLE001
                failures += 1
                print(f"FAIL  {name}: {exc}")
    print("\nAll tests passed." if not failures else f"\n{failures} test(s) failed.")
    sys.exit(1 if failures else 0)
