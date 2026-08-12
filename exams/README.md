# Practice Exams

Two self-grading Streamlit practice exams built from the course study guides.

| Exam | Questions | Points each | Total | App |
|---|---|---|---|---|
| PSY 230 Final (Statistics) | 30 | 5 | 150 | `psy230_practice_exam.py` |
| BIO 202 Final (Anatomy & Physiology II) | 75 | 2 | 150 | `bio202_practice_exam.py` |

## Running them

```bash
pip install -r exams/requirements.txt

streamlit run exams/psy230_practice_exam.py     # stats
streamlit run exams/bio202_practice_exam.py     # anatomy & physiology
```

Streamlit opens the exam in your browser at http://localhost:8501. Run one at a
time, or give the second one its own port:

```bash
streamlit run exams/bio202_practice_exam.py --server.port 8502
```

## What both exams do

- **A hint on every question.** Click *💡 Need a hint?* for a nudge toward the
  right approach. Hints never cost points.
- **Randomized every attempt.** Questions are drawn fresh, and the answer
  choices are reshuffled, so you can't memorize "the answer is the third one."
- **Navigate freely.** Move with Previous/Next, jump to any question from the
  sidebar, or flip the sidebar toggle to see all questions on one page.
- **A review gate before grading** that lists anything you left blank
  (unanswered counts as incorrect).
- **Full results review**: your score, a per-topic breakdown showing where the
  points went, and every question with the correct answer plus an explanation.
  Toggle *Show only the ones I missed* to focus on the gaps.
- **Reproducible versions.** Each attempt prints a seed in the sidebar. Enter
  that seed on the start screen to retake the exact same exam — useful for
  comparing before/after, or for studying with someone else.

## PSY 230 — what makes it different

The stats exam doesn't just shuffle a fixed list. Each question is produced by a
*generator* that invents new numbers every attempt: new sample sizes, new
confidence levels, new proportions, new regression equations, and a freshly
computed ANOVA table. The distractors are built from the specific mistakes the
problem invites — using z when σ is unknown, dividing by n instead of √n,
rounding a sample size down, using p̂ instead of p₀ in the standard error — so
guessing by elimination doesn't work.

Every attempt draws 6 questions from each of the five units:

- Confidence Intervals
- Hypothesis Testing
- Student's t-Distribution
- Correlation & Regression
- One-Way ANOVA

Critical values (z, t) and p-values (z, t, F) are computed exactly, in pure
Python, by `stats_utils.py` — verified against the answer key in the study
guide (t = 1.740 at df 17, F p-value 0.131 at df 2/18, and so on).

## BIO 202 — what makes it different

The A&P exam draws 75 questions from a bank of 121, balanced across the four
modules (~19 each):

- Module 4 — Respiratory System (Ch. 22)
- Module 5 — Digestive System (Ch. 23)
- Module 6 — Urinary System & Acid-Base Balance (Ch. 25–26)
- Module 7 — Reproductive System (Ch. 27)

Because the bank is larger than the exam, consecutive attempts overlap only
partially. Explanations give the reasoning, not just the fact — why the C rings
are open posteriorly, why intrinsic factor is the one indispensable gastric
secretion, why the corpus spongiosum stays less rigid than the cavernosa.

## Files

| File | Purpose |
|---|---|
| `exam_engine.py` | Shared Streamlit UI: selection, shuffling, navigation, hints, grading, review |
| `stats_utils.py` | Pure-Python z / t / F distributions (no SciPy needed) |
| `psy230_bank.py` | 43 randomized stats question generators |
| `bio202_bank.py` | 121 A&P questions with hints and explanations |
| `psy230_practice_exam.py` | Stats app entry point |
| `bio202_practice_exam.py` | A&P app entry point |
| `test_exams.py` | End-to-end tests (headless app runs + bank validation) |

## Tests

```bash
python exams/test_exams.py        # or: python -m pytest exams/test_exams.py
```

This runs both apps headlessly through Streamlit's testing harness — answering
all 30 and all 75 questions and confirming they grade to 150/150 — plus
validation of both banks across 300 random seeds (unique options, answer present
among the options, hint and explanation on every question).

## Adding your own questions

`bio202_bank.py` takes plain entries:

```python
Q(
    TOPIC_RESP,
    "Question stem (markdown is fine)",
    "The correct answer",
    ["Distractor 1", "Distractor 2", "Distractor 3"],
    "Hint shown on request",
    "Explanation shown in the results review",
)
```

`psy230_bank.py` takes a function decorated with `@generator` that returns the
same fields as a dict, so it can randomize numbers per attempt. Run the tests
afterward — they'll catch a duplicate option or a mismatched answer immediately.
