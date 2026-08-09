"""PSY 230 Final — randomized practice exam.

Run with:
    streamlit run exams/psy230_practice_exam.py
"""

from exam_engine import ExamConfig, run_exam
from psy230_bank import build_bank

CONFIG = ExamConfig(
    course_code="psy230",
    title="PSY 230 Final — Practice Exam",
    subtitle="30 questions · 5 points each · 150 points total",
    num_questions=30,
    points_per_question=5,
    bank_builder=build_bank,
    icon="📊",
    pass_mark=0.70,
    intro="""
### What's on this exam

Drawn from the PSY 230 Final Exam Study Guide, balanced across all five units:

| Unit | Questions |
|---|---|
| Confidence Intervals | 6 |
| Hypothesis Testing | 6 |
| Student's t-Distribution | 6 |
| Correlation & Regression | 6 |
| One-Way ANOVA | 6 |

Numbers in the computational problems (confidence intervals, sample size, test
statistics, ANOVA tables) are **generated fresh every attempt**, so retaking the
exam gives you genuinely new problems rather than the same ones reshuffled.
""",
)

run_exam(CONFIG)
