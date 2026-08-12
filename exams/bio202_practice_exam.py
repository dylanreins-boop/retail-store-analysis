"""BIO 202 Final — practice exam (Anatomy & Physiology II).

Run with:
    streamlit run exams/bio202_practice_exam.py
"""

from bio202_bank import build_bank
from exam_engine import ExamConfig, run_exam

CONFIG = ExamConfig(
    course_code="bio202",
    title="BIO 202 Final — Practice Exam",
    subtitle="75 questions · 2 points each · 150 points total",
    num_questions=75,
    points_per_question=2,
    bank_builder=build_bank,
    icon="🫀",
    pass_mark=0.70,
    intro="""
### What's on this exam

Built from the BIO 202 Final Study Guide, covering Modules 4–7 with an even
draw from each system:

| Module | System | Questions |
|---|---|---|
| 4 | Respiratory (Ch. 22) | ~19 |
| 5 | Digestive (Ch. 23) | ~19 |
| 6 | Urinary & Acid-Base Balance (Ch. 25–26) | ~19 |
| 7 | Reproductive (Ch. 27) | ~19 |

Questions are drawn from a bank considerably larger than the exam, and the
answer choices are reshuffled every attempt, so retaking it is genuine practice
rather than a memory test. **Every question has a hint** — open it any time,
it never costs you points.
""",
)

run_exam(CONFIG)
