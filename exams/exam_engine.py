"""Shared Streamlit engine for the practice exams.

A course supplies a *bank builder* -- a function that takes a `random.Random`
and returns a list of question dictionaries. The engine handles selection,
shuffling, navigation, hints, grading and the results review, so each course
file only has to worry about its content.

Question dictionary schema
--------------------------
    {
        "topic":       "Confidence Intervals",   # used for balancing + breakdown
        "question":    "Markdown question stem",
        "options":     ["A text", "B text", ...],   # 2+ unique strings
        "answer":      "A text",                    # must be one of `options`
        "hint":        "Nudge shown when the student asks for it",
        "explanation": "Shown in the results review",
        "table":       "optional markdown/LaTeX block rendered above options",
    }
"""

from __future__ import annotations

import inspect
import random
from dataclasses import dataclass, field
from typing import Callable, Dict, List, Optional

import streamlit as st

# Streamlit renamed the "fill the container" flag from `use_container_width` to
# `width="stretch"`. Detect which one this install accepts so the exam runs on
# older Streamlit builds too (Community Cloud does not always match the pin).
_FILL = (
    {"width": "stretch"}
    if "width" in inspect.signature(st.button).parameters
    else {"use_container_width": True}
)

Question = Dict[str, object]
BankBuilder = Callable[[random.Random], List[Question]]


@dataclass
class ExamConfig:
    course_code: str
    title: str
    subtitle: str
    num_questions: int
    points_per_question: int
    bank_builder: BankBuilder
    icon: str = "📝"
    intro: str = ""
    pass_mark: float = 0.70
    topic_order: List[str] = field(default_factory=list)


# ---------------------------------------------------------------------------
# Exam construction
# ---------------------------------------------------------------------------


def validate_bank(bank: List[Question]) -> List[str]:
    """Return a list of human-readable problems found in a question bank."""
    problems: List[str] = []
    for i, q in enumerate(bank):
        label = f"Q#{i} ({str(q.get('question', ''))[:60]}...)"
        for key in ("topic", "question", "options", "answer", "hint", "explanation"):
            if not q.get(key):
                problems.append(f"{label}: missing '{key}'")
        options = q.get("options") or []
        if len(options) < 2:
            problems.append(f"{label}: needs at least 2 options")
        if len(set(options)) != len(options):
            problems.append(f"{label}: duplicate options -> {options}")
        if q.get("answer") not in options:
            problems.append(f"{label}: answer not among options -> {q.get('answer')!r}")
    return problems


def select_balanced(bank: List[Question], count: int, rng: random.Random) -> List[Question]:
    """Pick `count` questions, spreading them evenly across topics."""
    by_topic: Dict[str, List[Question]] = {}
    for q in bank:
        by_topic.setdefault(str(q["topic"]), []).append(q)
    for questions in by_topic.values():
        rng.shuffle(questions)

    topics = list(by_topic)
    rng.shuffle(topics)

    chosen: List[Question] = []
    while len(chosen) < count and any(by_topic[t] for t in topics):
        for topic in topics:
            if by_topic[topic] and len(chosen) < count:
                chosen.append(by_topic[topic].pop())
    rng.shuffle(chosen)
    return chosen


def build_exam(config: ExamConfig, seed: int) -> List[Question]:
    """Build one randomized exam: fresh question instances, shuffled options."""
    rng = random.Random(seed)
    bank = config.bank_builder(rng)

    problems = validate_bank(bank)
    if problems:
        st.error("This question bank has problems:\n\n- " + "\n- ".join(problems[:20]))
        st.stop()

    if len(bank) < config.num_questions:
        st.error(
            f"Bank only has {len(bank)} questions but the exam needs "
            f"{config.num_questions}."
        )
        st.stop()

    exam = select_balanced(bank, config.num_questions, rng)
    for q in exam:
        options = list(q["options"])  # type: ignore[arg-type]
        rng.shuffle(options)
        q["options"] = options
    return exam


# ---------------------------------------------------------------------------
# Session state
# ---------------------------------------------------------------------------


def _state(config: ExamConfig) -> dict:
    key = f"exam_{config.course_code}"
    if key not in st.session_state:
        st.session_state[key] = {
            "phase": "start",
            "seed": None,
            "questions": [],
            "answers": {},
            "index": 0,
            "attempt": 0,
        }
    return st.session_state[key]


def _start_exam(config: ExamConfig, state: dict, seed: Optional[int]) -> None:
    state["seed"] = seed if seed is not None else random.randrange(1, 10**9)
    state["questions"] = build_exam(config, state["seed"])
    state["answers"] = {}
    state["index"] = 0
    state["attempt"] += 1
    state["phase"] = "taking"


def _record_answer(config: ExamConfig, state: dict, qi: int, widget_key: str) -> None:
    """Copy a radio's value into durable storage (widget state can be purged)."""
    value = st.session_state.get(widget_key)
    if value is not None:
        state["answers"][qi] = value


# ---------------------------------------------------------------------------
# Rendering
# ---------------------------------------------------------------------------


def _render_question(config: ExamConfig, state: dict, qi: int, q: Question) -> None:
    points = config.points_per_question
    st.markdown(f"#### Question {qi + 1} of {len(state['questions'])} · {points} points")
    st.caption(f"Topic: {q['topic']}")
    st.markdown(str(q["question"]))
    if q.get("table"):
        st.markdown(str(q["table"]))

    options: List[str] = list(q["options"])  # type: ignore[arg-type]
    saved = state["answers"].get(qi)
    widget_key = f"{config.course_code}_a{state['attempt']}_q{qi}"
    st.radio(
        "Select your answer:",
        options,
        index=options.index(saved) if saved in options else None,
        key=widget_key,
        on_change=_record_answer,
        args=(config, state, qi, widget_key),
    )
    # Also capture the value on plain reruns (e.g. clicking Next right after).
    _record_answer(config, state, qi, widget_key)

    with st.expander("💡 Need a hint?"):
        st.info(str(q["hint"]))


def _render_navigation(config: ExamConfig, state: dict) -> None:
    total = len(state["questions"])
    index = state["index"]
    left, middle, right = st.columns([1, 1, 1])

    with left:
        if st.button("⬅️ Previous", disabled=index == 0, **_FILL):
            state["index"] = max(0, index - 1)
            st.rerun()
    with middle:
        if st.button("🏁 Finish & grade", type="primary", **_FILL):
            state["phase"] = "review"
            st.rerun()
    with right:
        if st.button("Next ➡️", disabled=index >= total - 1, **_FILL):
            state["index"] = min(total - 1, index + 1)
            st.rerun()


def _render_sidebar(config: ExamConfig, state: dict) -> bool:
    """Sidebar controls. Returns True when 'show all questions' is on."""
    with st.sidebar:
        st.header("Exam control")
        total = len(state["questions"])
        answered = len(state["answers"])
        st.progress(answered / total if total else 0.0)
        st.write(f"**Answered:** {answered} / {total}")
        st.write(f"**Worth:** {config.points_per_question} pts each · "
                 f"{total * config.points_per_question} total")
        st.caption(f"Exam version (seed): `{state['seed']}`")

        show_all = st.checkbox("Show all questions on one page", value=False)

        if not show_all and total:
            labels = [
                f"{i + 1}. {'✅' if i in state['answers'] else '⬜'} {q['topic']}"
                for i, q in enumerate(state["questions"])
            ]
            picked = st.selectbox(
                "Jump to question",
                range(total),
                index=state["index"],
                format_func=lambda i: labels[i],
            )
            if picked != state["index"]:
                state["index"] = picked
                st.rerun()

        st.divider()
        if st.button("🔄 New randomized exam", **_FILL):
            _start_exam(config, state, None)
            st.rerun()
        if st.button("🚪 Back to start screen", **_FILL):
            state["phase"] = "start"
            st.rerun()
    return show_all


def _render_start(config: ExamConfig, state: dict) -> None:
    st.markdown(config.intro)
    total_points = config.num_questions * config.points_per_question
    col1, col2, col3 = st.columns(3)
    col1.metric("Questions", config.num_questions)
    col2.metric("Points each", config.points_per_question)
    col3.metric("Total points", total_points)

    st.divider()
    st.markdown(
        "Every attempt is **randomly generated**: a fresh draw of questions, "
        "shuffled answer choices, and (for the numeric problems) brand-new "
        "numbers. Every question has a hint you can open if you get stuck — "
        "hints never cost you points."
    )

    with st.expander("Advanced: reuse a specific exam version"):
        st.caption(
            "Leave blank for a brand-new random exam. Enter the seed printed on a "
            "previous attempt to take that exact version again."
        )
        seed_text = st.text_input("Seed", value="", key=f"{config.course_code}_seed")

    if st.button("▶️ Start practice exam", type="primary", **_FILL):
        seed: Optional[int] = None
        if seed_text.strip():
            try:
                seed = int(seed_text.strip())
            except ValueError:
                seed = abs(hash(seed_text.strip())) % (10**9)
        _start_exam(config, state, seed)
        st.rerun()


def _render_review_gate(config: ExamConfig, state: dict) -> None:
    """Confirmation screen listing unanswered questions before grading."""
    unanswered = [i + 1 for i in range(len(state["questions"])) if i not in state["answers"]]
    st.subheader("Ready to grade?")
    if unanswered:
        st.warning(
            f"**{len(unanswered)} unanswered** question(s): "
            + ", ".join(str(n) for n in unanswered)
            + ". Unanswered questions are scored as incorrect."
        )
    else:
        st.success("All questions answered.")

    col1, col2 = st.columns(2)
    if col1.button("⬅️ Keep working", **_FILL):
        state["phase"] = "taking"
        if unanswered:
            state["index"] = unanswered[0] - 1
        st.rerun()
    if col2.button("✅ Grade my exam", type="primary", **_FILL):
        state["phase"] = "results"
        st.rerun()


def _render_results(config: ExamConfig, state: dict) -> None:
    questions: List[Question] = state["questions"]
    points = config.points_per_question
    total_points = len(questions) * points

    correct = [i for i, q in enumerate(questions) if state["answers"].get(i) == q["answer"]]
    earned = len(correct) * points
    pct = earned / total_points if total_points else 0.0

    st.subheader("Results")
    col1, col2, col3 = st.columns(3)
    col1.metric("Score", f"{earned} / {total_points}")
    col2.metric("Percent", f"{pct * 100:.1f}%")
    col3.metric("Correct", f"{len(correct)} / {len(questions)}")

    if pct >= config.pass_mark:
        st.success(f"Above the {config.pass_mark * 100:.0f}% mark — nice work.")
    else:
        st.warning(f"Below the {config.pass_mark * 100:.0f}% mark — review the topics below.")

    # Per-topic breakdown
    topics: Dict[str, List[int]] = {}
    for i, q in enumerate(questions):
        topics.setdefault(str(q["topic"]), []).append(i)
    rows = []
    for topic, idxs in sorted(topics.items()):
        hits = sum(1 for i in idxs if state["answers"].get(i) == questions[i]["answer"])
        rows.append(
            {
                "Topic": topic,
                "Correct": f"{hits}/{len(idxs)}",
                "Points": f"{hits * points}/{len(idxs) * points}",
                "Score": f"{hits / len(idxs) * 100:.0f}%",
            }
        )
    st.markdown("**Where your points went**")
    st.dataframe(rows, hide_index=True, **_FILL)

    st.divider()
    only_missed = st.toggle("Show only the ones I missed", value=False)

    for i, q in enumerate(questions):
        given = state["answers"].get(i)
        is_right = given == q["answer"]
        if only_missed and is_right:
            continue
        mark = "✅" if is_right else "❌"
        with st.expander(f"{mark} Question {i + 1} — {q['topic']}", expanded=not is_right):
            st.markdown(str(q["question"]))
            if q.get("table"):
                st.markdown(str(q["table"]))
            st.markdown(f"**Your answer:** {given if given is not None else '_(left blank)_'}")
            st.markdown(f"**Correct answer:** {q['answer']}")
            st.info(str(q["explanation"]))

    st.divider()
    col1, col2 = st.columns(2)
    if col1.button("🔄 Take a new randomized exam", type="primary", **_FILL):
        _start_exam(config, state, None)
        st.rerun()
    if col2.button("🔁 Retry this same version", **_FILL):
        _start_exam(config, state, state["seed"])
        st.rerun()


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------


def run_exam(config: ExamConfig) -> None:
    st.set_page_config(page_title=config.title, page_icon=config.icon, layout="centered")
    st.title(f"{config.icon} {config.title}")
    st.caption(config.subtitle)

    state = _state(config)

    if state["phase"] == "start":
        _render_start(config, state)
        return

    show_all = _render_sidebar(config, state)

    if state["phase"] == "taking":
        if show_all:
            for qi, q in enumerate(state["questions"]):
                _render_question(config, state, qi, q)
                st.divider()
            if st.button("🏁 Finish & grade", type="primary", **_FILL):
                state["phase"] = "review"
                st.rerun()
        else:
            qi = state["index"]
            st.progress((qi + 1) / len(state["questions"]))
            _render_question(config, state, qi, state["questions"][qi])
            st.divider()
            _render_navigation(config, state)
    elif state["phase"] == "review":
        _render_review_gate(config, state)
    elif state["phase"] == "results":
        _render_results(config, state)
