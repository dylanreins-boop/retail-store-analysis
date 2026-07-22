# 📊 PSY 230 — Statistics Practice Exam

A randomized, self-grading **30-question practice midterm** (5 points each, **150
points total**) for an introductory statistics course (PSY 230), built with
[Streamlit](https://streamlit.io/).

It's designed for repeated practice: the questions and the numbers inside them are
**different every time you take it**, so you can drill the concepts instead of
memorizing one specific test.

---

## ✨ Features

- **30 randomized questions**, each worth **5 points** (150 points total), pulled
  from a large bank of question generators.
- **Every question has a "💡 Show Hint" button** that explains the method without
  giving away the answer.
- **Automatic grading** with a points total, score, percentage, and letter grade at
  the end.
- **Full review of every miss** — for each question you got wrong, it shows your
  answer, the correct answer, and a **step-by-step worked explanation**.
- **"Missed by topic" summary** so you can see which areas to study.
- **New random exam** and **retake** buttons.
- Flexible answers: numeric questions accept decimals (`0.25`), fractions (`9/21`),
  and percentages (`25%`).
- **No heavy dependencies** — only Streamlit. All the statistics (including the
  normal-curve areas) are computed with the Python standard library, so there's no
  need for `scipy` or `numpy`.

## 📚 Topics covered

Everything from the review sheet, including:

| Area | Examples |
|------|----------|
| Data & measurement | qualitative vs. quantitative; nominal / ordinal / interval / ratio; choosing the right graph |
| Sampling | simple random, stratified, cluster, systematic, convenience |
| Describing data | mean, median, mode; skewness & the mean–median relationship; effect of outliers; comparing standard deviations; class midpoints; reading a frequency histogram |
| Probability | basic probability with a die; independence and `P(A and B) = P(A)P(B)`; `P(A\|B)` for independent events; multiple independent trials (P(all), P(none)) |
| Normal distribution | Z-scores; areas under the standard normal curve (left, right, between); normal probabilities; the empirical rule (68–95–99.7) |
| Sampling distributions | the Central Limit Theorem; Z-scores for a sample mean using the standard error; how sample size affects standard error |

---

## 🚀 How to run it

You need **Python 3.9+** installed.

1. Install Streamlit (once):

   ```bash
   pip install -r requirements.txt
   ```

   *(or just `pip install streamlit`)*

2. Start the app:

   ```bash
   streamlit run statistics_exam.py
   ```

3. Your browser opens automatically at `http://localhost:8501`. If it doesn't,
   copy the URL from the terminal into your browser.

That's it — pick answers, use hints as needed, then click **"Submit exam and see my
score."**

---

## 🧠 How to use it to study

1. Take the exam and answer everything (use hints when you're stuck — they don't
   cost points).
2. Submit and read the **"Questions to review"** section carefully. Each miss has a
   full explanation of *how* to get the answer.
3. Check the **"Missed by topic"** line to see your weak spots.
4. Click **"New random exam"** and do it again. The numbers change, so you'll be
   practicing the method rather than memorizing answers.

---

## 🛠️ How it works (for the curious)

- Each topic has a small **generator function** that builds a fresh question with
  random numbers, the correct answer, a hint, and a worked explanation.
- `build_exam(seed)` samples a balanced, de-duplicated set of 30 questions.
- Numeric answers are graded with a small tolerance (so rounding is okay), and
  normal-curve areas are computed exactly with `math.erf`, matching a standard
  Z-table to 4 decimal places.

## 📁 Files

```
statistics_exam/
├── statistics_exam.py   # the Streamlit app (all logic + question bank)
├── requirements.txt     # just: streamlit
└── README.md            # this file
```

---

*Made as a study tool. Good luck on the exam! 🍀*
