"""PSY 230 practice-exam question bank.

Every entry is a *generator*: it is handed a `random.Random` and returns one
freshly randomized question. Numbers, scenarios and answer choices therefore
change on every attempt, so the exam cannot be memorized.

Content follows the PSY 230 Final Exam Study Guide:
confidence intervals, hypothesis testing, the Student's t distribution,
correlation & regression, and one-way ANOVA.
"""

from __future__ import annotations

import math
import random
from typing import Callable, Dict, List

from stats_utils import (
    f_sf,
    fmt,
    interval,
    t_alpha,
    t_critical,
    z_alpha,
    z_cdf,
    z_critical,
)

Question = Dict[str, object]

TOPIC_CI = "Confidence Intervals"
TOPIC_HT = "Hypothesis Testing"
TOPIC_T = "t-Distribution"
TOPIC_REG = "Correlation & Regression"
TOPIC_ANOVA = "One-Way ANOVA"

GENERATORS: List[Callable[[random.Random], Question]] = []


def generator(func: Callable[[random.Random], Question]) -> Callable[[random.Random], Question]:
    GENERATORS.append(func)
    return func


def build_options(correct: str, distractors: List[str], count: int = 4) -> List[str]:
    """Correct answer plus unique distractors, in a stable (pre-shuffle) order."""
    options = [correct]
    for d in distractors:
        if d not in options:
            options.append(d)
        if len(options) == count:
            break
    return options


def pct(level: float) -> str:
    return f"{level * 100:.0f}%"


# ===========================================================================
# Confidence intervals
# ===========================================================================


@generator
def g_z_critical(rng: random.Random) -> Question:
    level = rng.choice([0.80, 0.90, 0.95, 0.99])
    table = {0.80: 1.28, 0.90: 1.645, 0.95: 1.96, 0.99: 2.58}
    correct = f"z = {table[level]}"
    others = [f"z = {v}" for k, v in table.items() if k != level]
    rng.shuffle(others)
    return {
        "topic": TOPIC_CI,
        "question": f"What is the critical **z** value used to build a **{pct(level)} confidence interval**?",
        "options": build_options(correct, others + ["z = 1.00", "z = 2.33"]),
        "answer": correct,
        "hint": (
            "Split the leftover area between the two tails: you want the z with "
            f"{(1 - level) / 2:.3f} of the area in each tail, i.e. the z with "
            f"area {1 - (1 - level) / 2:.3f} to its left."
        ),
        "explanation": (
            f"For a {pct(level)} interval, α = {1 - level:.2f} and α/2 = {(1 - level) / 2:.3f} "
            f"in each tail, so z(α/2) = {table[level]}. The four values worth memorizing are "
            "80% → 1.28, 90% → 1.645, 95% → 1.96, 99% → 2.58."
        ),
    }


@generator
def g_conf_width(rng: random.Random) -> Question:
    increasing = rng.random() < 0.5
    direction = "increase" if increasing else "decrease"
    correct = (
        "The interval gets wider, because the critical z value gets larger"
        if increasing
        else "The interval gets narrower, because the critical z value gets smaller"
    )
    return {
        "topic": TOPIC_CI,
        "question": (
            f"All else being equal, what happens to a confidence interval when the "
            f"**confidence level {direction}s** (for example, going from "
            + ("90% to 99%" if increasing else "99% to 90%")
            + ")?"
        ),
        "options": build_options(
            correct,
            [
                "The interval gets wider, because the sample size shrinks",
                "The interval gets narrower, because the critical z value gets larger",
                "The width does not change; only the point estimate moves",
                "The interval becomes centered on a different sample mean",
            ],
        ),
        "answer": correct,
        "hint": "Look at what the confidence level actually changes in the formula: only the critical value.",
        "explanation": (
            "Confidence level enters the interval only through the critical value. Higher "
            "confidence → larger critical z → larger margin of error → wider interval. "
            "More confidence costs you precision."
        ),
    }


@generator
def g_moe_factors(rng: random.Random) -> Question:
    ask_not = rng.random() < 0.5
    if ask_not:
        correct = "The median and the mode of the sample"
        question = (
            "Which of the following has **no** effect on the margin of error of a "
            "confidence interval for the mean?"
        )
        distractors = [
            "The sample size",
            "The confidence level",
            "The standard deviation",
            "The standard deviation and the sample size",
        ]
    else:
        correct = "Sample size, confidence level, and standard deviation"
        question = (
            "Which of the following **do** affect the margin of error of a confidence "
            "interval for the mean?"
        )
        distractors = [
            "Sample mean, median, and mode",
            "Sample size, sample mean, and median",
            "Confidence level and the sample mean only",
            "Only the sample size",
        ]
    return {
        "topic": TOPIC_CI,
        "question": question,
        "options": build_options(correct, distractors),
        "answer": correct,
        "hint": "Write out E = z·σ/√n and check which symbols actually appear in it.",
        "explanation": (
            "The margin of error is E = z(α/2)·σ/√n. Only the critical value (confidence "
            "level), the standard deviation, and the sample size appear. Measures of center "
            "— mean, median, mode — shift where the interval sits, not how wide it is."
        ),
    }


@generator
def g_ci_proportion(rng: random.Random) -> Question:
    n = rng.choice([75, 80, 100, 120, 150, 200])
    p_true = rng.choice([0.55, 0.60, 0.65, 0.70, 0.75, 0.80])
    x = int(round(n * p_true))
    level = rng.choice([0.90, 0.95, 0.99])
    scenario = rng.choice(
        [
            ("residents surveyed about a new town park", "said they enjoyed it"),
            ("coin flips", "came up heads"),
            ("customers surveyed after a purchase", "said they were satisfied"),
            ("students polled about a schedule change", "supported the change"),
        ]
    )
    phat = x / n
    z = z_critical(level)
    moe = z * math.sqrt(phat * (1 - phat) / n)
    correct = interval(phat - moe, phat + moe, 3)

    z_wrong = z_critical(0.95 if level != 0.95 else 0.90)
    moe_wrong_z = z_wrong * math.sqrt(phat * (1 - phat) / n)
    moe_no_sqrt = z * (phat * (1 - phat) / n)
    moe_no_n = z * math.sqrt(phat * (1 - phat))
    moe_div_n = z * math.sqrt(phat * (1 - phat)) / n

    return {
        "topic": TOPIC_CI,
        "question": (
            f"Of **{n} {scenario[0]}**, **{x}** {scenario[1]}. Compute the "
            f"**{pct(level)} confidence interval for the population proportion**."
        ),
        "options": build_options(
            correct,
            [
                interval(phat - moe_wrong_z, phat + moe_wrong_z, 3),
                interval(phat - moe_no_sqrt, phat + moe_no_sqrt, 3),
                interval(phat - moe_no_n, phat + moe_no_n, 3),
                interval(phat - moe_div_n, phat + moe_div_n, 3),
            ],
        ),
        "answer": correct,
        "hint": (
            f"p̂ = {x}/{n} = {fmt(phat, 4)}. Use p̂ ± z·√(p̂q̂/n) with the {pct(level)} "
            f"critical value z = {fmt(z, 3)}."
        ),
        "explanation": (
            f"p̂ = {x}/{n} = {fmt(phat, 4)} and q̂ = {fmt(1 - phat, 4)}. "
            f"E = {fmt(z, 3)}·√({fmt(phat, 4)}·{fmt(1 - phat, 4)}/{n}) = {fmt(moe, 4)}. "
            f"The interval is {fmt(phat, 4)} ± {fmt(moe, 4)} = {correct}."
        ),
    }


@generator
def g_ci_mean_known_sigma(rng: random.Random) -> Question:
    n = rng.choice([36, 49, 64, 100, 121])
    sigma = rng.choice([5, 7, 8, 10, 12, 15])
    xbar = rng.choice([46.3, 52.0, 63.5, 77.0, 84.2, 98.6])
    level = rng.choice([0.90, 0.95, 0.99])
    scenario = rng.choice(
        [
            "the weight (in ounces) of cereal bags",
            "the recovery time (in days) after a medical procedure",
            "the daily commute time (in minutes) of city workers",
            "the resting heart rate (in bpm) of adult volunteers",
        ]
    )
    z = z_critical(level)
    moe = z * sigma / math.sqrt(n)
    correct = interval(xbar - moe, xbar + moe, 2)

    z_wrong = z_critical(0.95 if level != 0.95 else 0.99)
    moe_wrong_z = z_wrong * sigma / math.sqrt(n)
    moe_no_sqrt = z * sigma / n
    moe_no_div = z * sigma
    moe_sqrt_sigma = z * math.sqrt(sigma) / math.sqrt(n)

    return {
        "topic": TOPIC_CI,
        "question": (
            f"A study of **{scenario}** samples **n = {n}** items and finds a sample mean of "
            f"**{xbar}**. The population standard deviation is known to be **σ = {sigma}**. "
            f"Compute the **{pct(level)} confidence interval for the mean**."
        ),
        "options": build_options(
            correct,
            [
                interval(xbar - moe_wrong_z, xbar + moe_wrong_z, 2),
                interval(xbar - moe_no_sqrt, xbar + moe_no_sqrt, 2),
                interval(xbar - moe_no_div, xbar + moe_no_div, 2),
                interval(xbar - moe_sqrt_sigma, xbar + moe_sqrt_sigma, 2),
            ],
        ),
        "answer": correct,
        "hint": (
            f"σ is known, so use z: x̄ ± z·σ/√n. Here z = {fmt(z, 3)}, σ/√n = "
            f"{sigma}/√{n} = {fmt(sigma / math.sqrt(n), 4)}."
        ),
        "explanation": (
            f"The standard error is σ/√n = {sigma}/{fmt(math.sqrt(n), 1)} = "
            f"{fmt(sigma / math.sqrt(n), 4)}. E = {fmt(z, 3)} × {fmt(sigma / math.sqrt(n), 4)} = "
            f"{fmt(moe, 3)}, so the interval is {xbar} ± {fmt(moe, 3)} = {correct}. "
            "Note the sample mean is the center, never a bound."
        ),
    }


@generator
def g_sample_size(rng: random.Random) -> Question:
    level = rng.choice([0.90, 0.95, 0.99])
    sigma, error = rng.choice(
        [
            (10, 5),
            (10, 2),
            (5, 2),
            (5, 1),
            (12, 3),
            (15, 4),
            (20, 5),
            (25, 10),
            (25, 5),
            (30, 6),
        ]
    )
    z = z_critical(level)
    raw = (z * sigma / error) ** 2
    correct_n = math.ceil(raw)
    return {
        "topic": TOPIC_CI,
        "question": (
            f"You want a **{pct(level)} confidence interval for the mean** with a margin of "
            f"error of **{error}**. If the population standard deviation is **σ = {sigma}**, "
            "what is the **minimum sample size** required?"
        ),
        "options": build_options(
            f"n = {correct_n}",
            [
                f"n = {math.floor(raw)}",
                f"n = {math.ceil(z * sigma / error)}",
                f"n = {math.ceil((z * sigma / error) ** 2 / 2)}",
                f"n = {math.ceil(raw) + rng.choice([7, 11, 15])}",
                f"n = {max(2, math.ceil(raw) - rng.choice([3, 5, 9]))}",
            ],
        ),
        "answer": f"n = {correct_n}",
        "hint": (
            "Solve E = z·σ/√n for n, which gives n = (z·σ/E)². Sample size is **always** "
            "rounded **up** to the next whole number."
        ),
        "explanation": (
            f"n = (z·σ/E)² = ({fmt(z, 3)} × {sigma} / {error})² = {fmt(raw, 4)}. "
            f"Rounding up (never down — rounding down would leave the margin of error too big) "
            f"gives n = {correct_n}."
        ),
    }


@generator
def g_ci_interpretation(rng: random.Random) -> Question:
    level = rng.choice([0.90, 0.95, 0.99])
    reps = 1000
    expected = int(reps * level)
    correct = (
        f"If we repeated this sampling process many times, about {pct(level)} of the "
        "intervals we built would contain the true population parameter"
    )
    return {
        "topic": TOPIC_CI,
        "question": f"What does a **{pct(level)} confidence interval** actually tell us?",
        "options": build_options(
            correct,
            [
                f"There is a {pct(level)} chance the true parameter falls inside this particular interval",
                f"{pct(level)} of the sample data values fall inside the interval",
                f"{pct(level)} of all future sample means will fall inside the interval",
                "The sample mean has a 95% chance of being correct",
            ],
        ),
        "answer": correct,
        "hint": (
            "The confidence level describes the long-run behavior of the *procedure*, not "
            "the probability that one specific interval is lucky."
        ),
        "explanation": (
            f"Confidence is a statement about the method. If you built {reps} different "
            f"{pct(level)} intervals, you'd expect roughly {expected} of them to capture the "
            "true parameter. The parameter is a fixed number — a particular interval either "
            f"contains it or it doesn't, so 'a {pct(level)} chance this interval contains it' "
            "is the classic misinterpretation."
        ),
    }


@generator
def g_ci_not_interpretation(rng: random.Random) -> Question:
    level = rng.choice([0.90, 0.95, 0.99])
    correct = (
        f"That there is a {pct(level)} probability the population parameter lies inside "
        "this specific interval"
    )
    return {
        "topic": TOPIC_CI,
        "question": (
            f"Which statement is **NOT** a valid interpretation of a {pct(level)} confidence interval?"
        ),
        "options": build_options(
            correct,
            [
                "That the interval gives a plausible range of values for the population parameter",
                f"That {pct(level)} of intervals built this way would capture the true parameter",
                "That the interval is centered on the sample statistic",
                "That a higher confidence level would produce a wider interval",
            ],
        ),
        "answer": correct,
        "hint": "One of these treats a fixed population parameter as if it were random.",
        "explanation": (
            "The population parameter is fixed, not random, so we can't assign a probability "
            "to it landing in one interval. The confidence level refers to the long-run success "
            "rate of the procedure across repeated samples."
        ),
    }


@generator
def g_moe_from_ci(rng: random.Random) -> Question:
    center = rng.choice([12.4, 25.0, 48.6, 63.2, 80.5])
    moe = rng.choice([1.5, 2.4, 3.0, 4.6, 5.2])
    low, high = center - moe, center + moe
    ask_moe = rng.random() < 0.5
    if ask_moe:
        correct = fmt(moe, 2)
        question = (
            f"A confidence interval for the mean is reported as **({fmt(low, 2)}, {fmt(high, 2)})**. "
            "What is the **margin of error**?"
        )
        distractors = [fmt(2 * moe, 2), fmt(center, 2), fmt(moe / 2, 2), fmt(high, 2)]
        hint = "The margin of error is half the total width of the interval."
        explanation = (
            f"Width = {fmt(high, 2)} − {fmt(low, 2)} = {fmt(2 * moe, 2)}, and the margin of "
            f"error is half of that: {fmt(moe, 2)}. Equivalently, E = upper bound − center."
        )
    else:
        correct = fmt(center, 2)
        question = (
            f"A confidence interval for the mean is reported as **({fmt(low, 2)}, {fmt(high, 2)})**. "
            "What was the **sample mean** (the point estimate)?"
        )
        distractors = [fmt(moe, 2), fmt(low, 2), fmt(high, 2), fmt(2 * moe, 2)]
        hint = "The point estimate always sits exactly in the middle of the interval."
        explanation = (
            f"The sample mean is the midpoint: ({fmt(low, 2)} + {fmt(high, 2)})/2 = "
            f"{fmt(center, 2)}. The interval is always built as x̄ ± E."
        )
    return {
        "topic": TOPIC_CI,
        "question": question,
        "options": build_options(correct, distractors),
        "answer": correct,
        "hint": hint,
        "explanation": explanation,
    }


@generator
def g_ci_sample_size_effect(rng: random.Random) -> Question:
    quadruple = rng.random() < 0.5
    factor = 4 if quadruple else 9
    root = 2 if quadruple else 3
    correct = f"The margin of error is cut to 1/{root} of its original size"
    return {
        "topic": TOPIC_CI,
        "question": (
            f"Holding the confidence level and standard deviation constant, what happens to the "
            f"margin of error for the mean if the sample size is multiplied by **{factor}**?"
        ),
        "options": build_options(
            correct,
            [
                f"The margin of error is cut to 1/{factor} of its original size",
                f"The margin of error is multiplied by {root}",
                "The margin of error does not change",
                f"The margin of error is multiplied by {factor}",
            ],
        ),
        "answer": correct,
        "hint": "n sits under a square root in E = z·σ/√n.",
        "explanation": (
            f"E = z·σ/√n. Multiplying n by {factor} multiplies √n by {root}, so E is divided "
            f"by {root}. Precision improves with the *square root* of sample size — to halve "
            "the margin of error you need four times the data."
        ),
    }


# ===========================================================================
# Hypothesis testing
# ===========================================================================


@generator
def g_hypothesis_pair(rng: random.Random) -> Question:
    param = rng.choice(["mean", "proportion"])
    tail = rng.choice(["left-tailed", "right-tailed", "two-tailed"])
    sym, zero = ("μ", "μ₀") if param == "mean" else ("p", "p₀")
    sign = {"left-tailed": "<", "right-tailed": ">", "two-tailed": "≠"}[tail]
    correct = f"H₀: {sym} = {zero}  vs.  H₁: {sym} {sign} {zero}"
    wrong_signs = [s for s in ["<", ">", "≠"] if s != sign]
    distractors = [f"H₀: {sym} = {zero}  vs.  H₁: {sym} {s} {zero}" for s in wrong_signs]
    distractors.append(f"H₀: {sym} {sign} {zero}  vs.  H₁: {sym} = {zero}")
    other = "p" if param == "mean" else "μ"
    other_zero = "p₀" if param == "mean" else "μ₀"
    distractors.append(f"H₀: {other} = {other_zero}  vs.  H₁: {other} {sign} {other_zero}")
    return {
        "topic": TOPIC_HT,
        "question": (
            f"Which set of hypotheses is used for a **{tail} hypothesis test for the "
            f"{param}**?"
        ),
        "options": build_options(correct, distractors),
        "answer": correct,
        "hint": (
            "The null always states equality; the alternative carries the direction. "
            f"'{tail}' tells you which sign the alternative uses."
        ),
        "explanation": (
            f"For a {tail} test about the {param}: H₀: {sym} = {zero} versus H₁: {sym} {sign} {zero}. "
            "The null hypothesis is identical for all three test types — only the alternative "
            "changes, and the equals sign never appears in H₁."
        ),
    }


@generator
def g_null_constant(rng: random.Random) -> Question:
    correct = "It always contains the equals sign and is the same for all three test types"
    return {
        "topic": TOPIC_HT,
        "question": "What is one thing that is always constant about the **null hypothesis**?",
        "options": build_options(
            correct,
            [
                "It always contains a strict inequality (< or >)",
                "It always states what the researcher is trying to prove",
                "It changes sign depending on whether the test is left- or right-tailed",
                "It is always rejected when the sample statistic differs from the claim",
            ],
        ),
        "answer": correct,
        "hint": "Compare H₀ across left-tailed, right-tailed, and two-tailed tests — what never moves?",
        "explanation": (
            "H₀ is written with an equals sign (μ = μ₀ or p = p₀) for every test type. That "
            "single assumed value is what lets us build the sampling distribution and compute "
            "a test statistic in the first place. The direction lives entirely in H₁."
        ),
    }


@generator
def g_prove_hypothesis(rng: random.Random) -> Question:
    correct = "The alternative hypothesis"
    return {
        "topic": TOPIC_HT,
        "question": (
            "If you want to gather statistical evidence that a specific claim is **true**, "
            "which hypothesis does that claim need to be?"
        ),
        "options": build_options(
            correct,
            [
                "The null hypothesis",
                "Either one — it makes no difference",
                "It must appear in both the null and the alternative",
                "Neither; hypothesis tests cannot support a specific claim",
            ],
        ),
        "answer": correct,
        "hint": "A test can only ever reject H₀ — it can never prove H₀ true.",
        "explanation": (
            "Hypothesis testing can reject the null in favor of the alternative, but it can "
            "never accept the null. So the claim you hope to support must be the alternative "
            "hypothesis; the null is the status quo you try to knock down."
        ),
    }


@generator
def g_pvalue_definition(rng: random.Random) -> Question:
    correct = (
        "The probability, assuming H₀ is true, of getting a test statistic at least as "
        "extreme as the one observed"
    )
    return {
        "topic": TOPIC_HT,
        "question": "What does a **p-value** represent?",
        "options": build_options(
            correct,
            [
                "The probability that the null hypothesis is true",
                "The probability that the alternative hypothesis is true",
                "The probability of making the wrong decision in the test",
                "The proportion of the sample that supports the alternative hypothesis",
            ],
        ),
        "answer": correct,
        "hint": "Everything about a p-value is computed *assuming the null hypothesis is true*.",
        "explanation": (
            "The p-value answers: 'if H₀ really were true, how surprising is data like mine?' "
            "It is a probability about the data given H₀ — not a probability about H₀ itself. "
            "Decision rule: p ≤ α → reject H₀; p > α → fail to reject H₀."
        ),
    }


@generator
def g_pvalue_decision(rng: random.Random) -> Question:
    alpha = rng.choice([0.01, 0.05, 0.10])
    reject = rng.random() < 0.5
    if reject:
        p = round(rng.uniform(0.001, alpha * 0.85), 4)
        correct = "Reject the null hypothesis — the result is statistically significant"
    else:
        p = round(rng.uniform(alpha * 1.3, min(0.9, alpha * 6)), 4)
        correct = "Fail to reject the null hypothesis — the result is not statistically significant"
    return {
        "topic": TOPIC_HT,
        "question": (
            f"A hypothesis test run at the **α = {alpha}** level produces a **p-value of {p}**. "
            "What is the correct decision?"
        ),
        "options": build_options(
            correct,
            [
                "Reject the null hypothesis — the result is statistically significant",
                "Fail to reject the null hypothesis — the result is not statistically significant",
                "Accept the null hypothesis as true",
                "The test is inconclusive; no decision can be made",
            ],
        ),
        "answer": correct,
        "hint": f"Compare {p} with α = {alpha}. Small p-values are evidence against H₀.",
        "explanation": (
            f"p = {p} is {'smaller' if reject else 'larger'} than α = {alpha}, so we "
            f"{'reject' if reject else 'fail to reject'} H₀. Note that 'accept the null' is "
            "never a valid conclusion — failing to reject only means we lack sufficient evidence."
        ),
    }


@generator
def g_pvalue_computation(rng: random.Random) -> Question:
    tail = rng.choice(["left-tailed", "right-tailed", "two-tailed"])
    mapping = {
        "left-tailed": "Find the area under the standard normal curve to the **left** of the z-statistic",
        "right-tailed": "Find the area under the standard normal curve to the **right** of the z-statistic",
        "two-tailed": (
            "Find the area in the tail beyond the z-statistic and **double it**"
        ),
    }
    correct = mapping[tail]
    distractors = [v for k, v in mapping.items() if k != tail]
    distractors.append("Find the area between zero and the z-statistic")
    distractors.append("Subtract the z-statistic from the significance level α")
    return {
        "topic": TOPIC_HT,
        "question": f"After computing the z-statistic in a **{tail} z-test**, how do you find the p-value?",
        "options": build_options(correct, distractors),
        "answer": correct,
        "hint": "The p-value is the area in the direction(s) the alternative hypothesis points.",
        "explanation": (
            "Left-tailed → area to the left of z. Right-tailed → area to the right of z. "
            "Two-tailed → find the tail area beyond |z| and double it (if z is positive take "
            "the right-tail area and double; if negative take the left-tail area and double), "
            "because 'extreme' means extreme in either direction."
        ),
    }


@generator
def g_conclusion_wording(rng: random.Random) -> Question:
    correct = "Reject the null hypothesis, or fail to reject the null hypothesis"
    return {
        "topic": TOPIC_HT,
        "question": "What are the **only** appropriate conclusions from a hypothesis test?",
        "options": build_options(
            correct,
            [
                "Accept the null hypothesis, or accept the alternative hypothesis",
                "Prove the null hypothesis, or prove the alternative hypothesis",
                "Reject the null hypothesis, or accept the null hypothesis",
                "Reject the alternative hypothesis, or accept the alternative hypothesis",
            ],
        ),
        "answer": correct,
        "hint": "There is one phrase that should never appear in a statistics conclusion: 'accept the null.'",
        "explanation": (
            "We either reject H₀ (equivalently, conclude in favor of H₁) or fail to reject H₀. "
            "Absence of evidence isn't evidence of absence, so we never 'accept' or 'prove' the "
            "null — the data may simply be too limited to detect a difference."
        ),
    }


@generator
def g_prop_test_conclusion(rng: random.Random) -> Question:
    right_tailed = rng.random() < 0.5
    p0 = rng.choice([0.50, 0.60, 0.70, 0.75, 0.80, 0.85])
    n = rng.choice([90, 95, 100, 120, 150])
    shift = rng.choice([0.03, 0.05, 0.07, 0.09])
    alpha = rng.choice([0.01, 0.05, 0.10])
    phat_target = min(0.97, p0 + shift) if right_tailed else max(0.05, p0 - shift)
    x = int(round(n * phat_target))
    phat = x / n
    se = math.sqrt(p0 * (1 - p0) / n)
    z = (phat - p0) / se
    p_value = 1 - z_cdf(z) if right_tailed else z_cdf(z)
    reject = p_value < alpha

    if right_tailed:
        stem = (
            f"A claim states that the population proportion is **{p0:.0%}**. In a random sample "
            f"of **{n}**, **{x}** were successes. Test at the **α = {alpha}** level whether the "
            "true proportion is **greater than** the claimed value."
        )
        sign = ">"
    else:
        stem = (
            f"A company claims **at least {p0:.0%}** of its clients are satisfied. In a random "
            f"sample of **{n}** clients, **{x}** said they were satisfied. Test at the "
            f"**α = {alpha}** level whether the true satisfaction rate is **less than** {p0:.0%}."
        )
        sign = "<"

    if reject:
        correct = (
            f"Yes — p ≈ {fmt(p_value, 4)} < α = {alpha}, so reject H₀ and conclude the "
            f"proportion is {'greater' if right_tailed else 'less'} than {p0:.0%}"
        )
    else:
        correct = (
            f"No — p ≈ {fmt(p_value, 4)} > α = {alpha}, so fail to reject H₀; there is not "
            f"enough evidence the proportion is {'greater' if right_tailed else 'less'} than {p0:.0%}"
        )
    distractors = [
        f"Yes — p ≈ {fmt(p_value, 4)} < α = {alpha}, so reject H₀ and conclude the "
        f"proportion is {'greater' if right_tailed else 'less'} than {p0:.0%}",
        f"No — p ≈ {fmt(p_value, 4)} > α = {alpha}, so fail to reject H₀; there is not "
        f"enough evidence the proportion is {'greater' if right_tailed else 'less'} than {p0:.0%}",
        f"Yes — p ≈ {fmt(p_value, 4)}, so we accept the null hypothesis as true",
        f"No — the sample proportion p̂ = {fmt(phat, 4)} differs from {p0:.0%}, so the test cannot be run",
    ]
    return {
        "topic": TOPIC_HT,
        "question": stem,
        "options": build_options(correct, distractors),
        "answer": correct,
        "hint": (
            f"p̂ = {x}/{n} = {fmt(phat, 4)}. Use z = (p̂ − p₀)/√(p₀q₀/n) — note the standard "
            f"error uses the **claimed** p₀ = {p0}, not p̂ — then compare the tail area to α."
        ),
        "explanation": (
            f"H₀: p = {p0} vs. H₁: p {sign} {p0}. "
            f"SE = √({p0}×{fmt(1 - p0, 2)}/{n}) = {fmt(se, 4)}; "
            f"z = ({fmt(phat, 4)} − {p0})/{fmt(se, 4)} = {fmt(z, 3)}. "
            f"The {'right' if right_tailed else 'left'}-tail area gives p ≈ {fmt(p_value, 4)}, which is "
            f"{'less' if reject else 'greater'} than α = {alpha}, so we "
            f"{'reject H₀' if reject else 'fail to reject H₀'}."
        ),
    }


@generator
def g_prop_test_zstat(rng: random.Random) -> Question:
    p0 = rng.choice([0.40, 0.50, 0.60, 0.75, 0.80])
    n = rng.choice([64, 100, 144, 200])
    x = int(round(n * (p0 + rng.choice([-0.08, -0.05, 0.05, 0.08]))))
    phat = x / n
    se = math.sqrt(p0 * (1 - p0) / n)
    z = (phat - p0) / se
    se_wrong = math.sqrt(phat * (1 - phat) / n)
    return {
        "topic": TOPIC_HT,
        "question": (
            f"A hypothesis test uses H₀: p = {p0} against a one-sided alternative. A sample of "
            f"**n = {n}** contains **{x}** successes. What is the **test statistic**?"
        ),
        "options": build_options(
            f"z = {fmt(z, 3)}",
            [
                f"z = {fmt((phat - p0) / se_wrong, 3)}",
                f"z = {fmt((phat - p0) / (p0 * (1 - p0) / n), 3)}",
                f"z = {fmt((phat - p0) * math.sqrt(n), 3)}",
                f"z = {fmt(-z, 3)}",
                f"z = {fmt(phat - p0, 3)}",
            ],
        ),
        "answer": f"z = {fmt(z, 3)}",
        "hint": (
            f"z = (p̂ − p₀)/√(p₀q₀/n). Compute p̂ = {x}/{n} = {fmt(phat, 4)} first, and build "
            "the standard error from the hypothesized p₀."
        ),
        "explanation": (
            f"p̂ = {fmt(phat, 4)}. SE = √({p0}({fmt(1 - p0, 2)})/{n}) = {fmt(se, 4)}. "
            f"z = ({fmt(phat, 4)} − {p0})/{fmt(se, 4)} = {fmt(z, 3)}. A common error is using "
            "p̂ instead of p₀ inside the standard error — for a hypothesis test the null value wins."
        ),
    }


@generator
def g_prop_assumptions(rng: random.Random) -> Question:
    correct = "np ≥ 5 and nq ≥ 5 — at least 5 expected successes and 5 expected failures"
    return {
        "topic": TOPIC_HT,
        "question": (
            "Before running a **z-test for a population proportion**, which assumption must "
            "be validated?"
        ),
        "options": build_options(
            correct,
            [
                "n ≥ 30, regardless of the value of p",
                "The population standard deviation σ must be known",
                "The sample proportion must be greater than 0.5",
                "The data must be normally distributed within each group",
            ],
        ),
        "answer": correct,
        "hint": "The normal curve is standing in for a binomial distribution — when is that safe?",
        "explanation": (
            "A z-test for a proportion approximates the binomial with a normal distribution. "
            "That approximation is trustworthy when np ≥ 5 and nq ≥ 5, i.e. you expect at least "
            "5 successes and 5 failures. The sample must also be random and independent."
        ),
    }


@generator
def g_alt_hypothesis_word(rng: random.Random) -> Question:
    scenarios = [
        {
            "stem": (
                "Cinnabon claims their cinnamon rolls weigh **7 ounces** on average. You believe "
                "the rolls are **larger** than claimed. What is the alternative hypothesis?"
            ),
            "correct": "H₁: μ > 7",
            "distractors": ["H₁: μ < 7", "H₁: μ ≠ 7", "H₁: μ = 7", "H₁: p > 7"],
            "why": "'Larger than claimed' is a right-tailed claim about the mean weight, so H₁: μ > 7.",
        },
        {
            "stem": (
                "A company selling mixed nuts claims their packages contain **no more than 50% "
                "peanuts**. You suspect there are **more** than 50% peanuts. What is the "
                "alternative hypothesis?"
            ),
            "correct": "H₁: p > 0.5",
            "distractors": ["H₁: p < 0.5", "H₁: p ≠ 0.5", "H₁: μ > 0.5", "H₁: p = 0.5"],
            "why": (
                "Peanut content is a proportion, and the suspicion is that it exceeds the claim, "
                "so H₁: p > 0.5 (right-tailed)."
            ),
        },
        {
            "stem": (
                "An insurance company claims it saves new members **$500** on average when they "
                "switch. A sample of 35 new members shows an average savings of **$350**, and you "
                "want to test whether the true savings is **less** than claimed. What is the "
                "alternative hypothesis?"
            ),
            "correct": "H₁: μ < 500",
            "distractors": ["H₁: μ < 350", "H₁: μ > 500", "H₁: μ ≠ 350", "H₁: μ = 500"],
            "why": (
                "Hypotheses are always written about the **claimed** population value, never the "
                "sample statistic. The claim is $500 and you suspect the truth is lower, so H₁: μ < 500. "
                "The $350 is the sample evidence used to test it."
            ),
        },
        {
            "stem": (
                "A manufacturer claims a machine fills bottles with **16 ounces** on average. "
                "Quality control wants to detect **any** deviation, high or low. What is the "
                "alternative hypothesis?"
            ),
            "correct": "H₁: μ ≠ 16",
            "distractors": ["H₁: μ > 16", "H₁: μ < 16", "H₁: μ = 16", "H₁: p ≠ 16"],
            "why": "'Any deviation in either direction' is the definition of a two-tailed test: H₁: μ ≠ 16.",
        },
        {
            "stem": (
                "A university claims **80%** of its graduates find a job within six months. A "
                "student group believes the true rate is **lower**. What is the alternative "
                "hypothesis?"
            ),
            "correct": "H₁: p < 0.80",
            "distractors": ["H₁: p > 0.80", "H₁: p ≠ 0.80", "H₁: μ < 0.80", "H₁: p = 0.80"],
            "why": "A proportion claim suspected of being too high gives a left-tailed test: H₁: p < 0.80.",
        },
    ]
    s = rng.choice(scenarios)
    return {
        "topic": TOPIC_HT,
        "question": s["stem"],
        "options": build_options(s["correct"], list(s["distractors"])),
        "answer": s["correct"],
        "hint": (
            "Ask two things: is this about a mean (μ) or a proportion (p), and does the "
            "suspicion point up, down, or both ways? Always use the claimed value, not the sample value."
        ),
        "explanation": s["why"],
    }


# ===========================================================================
# Student's t distribution
# ===========================================================================


@generator
def g_t_critical_ci(rng: random.Random) -> Question:
    n = rng.choice([8, 12, 15, 18, 22, 25, 29, 40])
    level = rng.choice([0.90, 0.95, 0.99])
    df = n - 1
    correct = fmt(t_critical(level, df), 3)
    distractors = [
        fmt(t_critical(level, n), 3),
        fmt(t_alpha(1 - level, df), 3),
        fmt(t_critical(0.95 if level != 0.95 else 0.90, df), 3),
        fmt(z_critical(level), 3),
        fmt(t_critical(level, max(1, df - 2)), 3),
    ]
    return {
        "topic": TOPIC_T,
        "question": (
            f"Use the Student's t distribution to find the critical **t value for a "
            f"{pct(level)} confidence interval** when the sample size is **n = {n}**."
        ),
        "options": build_options(correct, distractors),
        "answer": correct,
        "hint": (
            f"Degrees of freedom are n − 1 = {df}. A confidence interval is two-sided, so put "
            f"{(1 - level) / 2:.3f} in each tail."
        ),
        "explanation": (
            f"With df = n − 1 = {df} and {(1 - level) / 2:.3f} in each tail, the critical value "
            f"is t = {correct}. Using df = n instead of n − 1 is the most common slip."
        ),
    }


@generator
def g_t_critical_test(rng: random.Random) -> Question:
    tail = rng.choice(["Left tailed", "Right tailed", "Two tailed"])
    n = rng.choice([5, 8, 12, 15, 17, 22, 25, 30])
    alpha = rng.choice([0.01, 0.05, 0.10])
    df = n - 1
    if tail == "Two tailed":
        value = t_alpha(alpha / 2, df)
        correct = f"±{fmt(value, 3)}"
        distractors = [
            f"±{fmt(t_alpha(alpha, df), 3)}",
            f"{fmt(value, 3)}",
            f"±{fmt(t_alpha(alpha / 2, n), 3)}",
            f"±{fmt(z_critical(1 - alpha), 3)}",
            f"±{fmt(t_alpha(alpha / 2, max(1, df - 3)), 3)}",
        ]
    else:
        value = t_alpha(alpha, df)
        signed = -value if tail == "Left tailed" else value
        correct = fmt(signed, 3)
        distractors = [
            fmt(-signed, 3),
            fmt(math.copysign(t_alpha(alpha / 2, df), signed), 3),
            fmt(math.copysign(t_alpha(alpha, n), signed), 3),
            fmt(math.copysign(z_alpha(alpha), signed), 3),
            fmt(math.copysign(t_alpha(alpha, max(1, df - 3)), signed), 3),
        ]
    return {
        "topic": TOPIC_T,
        "question": (
            "A hypothesis test for the mean is run using the t distribution. What is the "
            f"**critical t value** for a **{tail.lower()} test with n = {n} and α = {alpha}**?"
        ),
        "options": build_options(correct, distractors),
        "answer": correct,
        "hint": (
            f"df = n − 1 = {df}. "
            + (
                "A two-tailed test splits α in half — α/2 in each tail — and has two critical values."
                if tail == "Two tailed"
                else f"A {tail.lower()} test puts all of α = {alpha} in one tail, and the critical value "
                f"takes the sign of that tail."
            )
        ),
        "explanation": (
            f"With df = {df} and α = {alpha}, a {tail.lower()} test has critical value {correct}. "
            + (
                "For two-tailed tests look up α/2 = "
                f"{alpha / 2} and use ± the result."
                if tail == "Two tailed"
                else "Left-tailed critical values are negative; right-tailed are positive."
            )
        ),
    }


@generator
def g_t_df_behavior(rng: random.Random) -> Question:
    correct = "It approaches the standard normal (z) distribution"
    return {
        "topic": TOPIC_T,
        "question": "As the **degrees of freedom increase**, what happens to the Student's t distribution?",
        "options": build_options(
            correct,
            [
                "It becomes more spread out with heavier tails",
                "It becomes skewed to the right",
                "It approaches a uniform distribution",
                "It stays exactly the same; df affects only the mean",
            ],
        ),
        "answer": correct,
        "hint": "Think about why the t distribution has fatter tails than z in the first place: extra uncertainty from estimating σ.",
        "explanation": (
            "The t distribution has heavier tails because s is estimating σ. As df grows, s "
            "becomes a better estimate, the extra uncertainty shrinks, and the t curve converges "
            "to the standard normal curve."
        ),
    }


@generator
def g_t_df_critical(rng: random.Random) -> Question:
    correct = "They get smaller, eventually approaching the critical z values"
    return {
        "topic": TOPIC_T,
        "question": (
            "As the degrees of freedom (or sample size) increase, what happens to the "
            "**critical t values**?"
        ),
        "options": build_options(
            correct,
            [
                "They get larger, eventually exceeding the critical z values",
                "They stay constant regardless of sample size",
                "They approach zero",
                "They alternate between positive and negative values",
            ],
        ),
        "answer": correct,
        "hint": "Compare t at df = 5 with t at df = 100 for the same confidence level, and compare both with 1.96.",
        "explanation": (
            f"For 95% confidence: df = 5 gives t = {fmt(t_critical(0.95, 5), 3)}, df = 30 gives "
            f"t = {fmt(t_critical(0.95, 30), 3)}, df = 100 gives t = {fmt(t_critical(0.95, 100), 3)} "
            "— all shrinking toward z = 1.96. Bigger samples need less of a penalty for estimating σ."
        ),
    }


@generator
def g_t_assumptions(rng: random.Random) -> Question:
    correct = (
        "σ is unknown, the data come from a normal distribution, and there are no outliers"
    )
    return {
        "topic": TOPIC_T,
        "question": (
            "What assumptions are required to use the **Student's t distribution** for a "
            "confidence interval or hypothesis test about the mean?"
        ),
        "options": build_options(
            correct,
            [
                "σ is known, the data are normal, and n > 100",
                "The data are skewed and the sample size is small",
                "The population proportion satisfies np ≥ 5 and nq ≥ 5",
                "All samples have equal variances and there are at least three groups",
            ],
        ),
        "answer": correct,
        "hint": "Two of the wrong answers describe the assumptions for *other* procedures (proportion z-test, ANOVA).",
        "explanation": (
            "Use t when the population standard deviation is unknown (so s stands in for it), "
            "the underlying data are approximately normal, there are no outliers, and the "
            "sample is random. Everything else matches the z procedure."
        ),
    }


@generator
def g_z_or_t(rng: random.Random) -> Question:
    correct = "Whether the population standard deviation σ is known"
    return {
        "topic": TOPIC_T,
        "question": (
            "What is the **main indicator** of whether to use the z or the t distribution when "
            "running a test for the mean?"
        ),
        "options": build_options(
            correct,
            [
                "Whether the sample size is greater than 30",
                "Whether the test is one-tailed or two-tailed",
                "Whether the significance level is 0.05 or smaller",
                "Whether the data are measured on a continuous scale",
            ],
        ),
        "answer": correct,
        "hint": "One piece of information decides it: do you have the *population* standard deviation, or only the sample's?",
        "explanation": (
            "Known σ → z. Unknown σ (you only have the sample standard deviation s) → t. The "
            "other assumptions — random sample, normality, no outliers — are the same either way."
        ),
    }


@generator
def g_df_calc(rng: random.Random) -> Question:
    n = rng.choice([9, 14, 16, 21, 26, 31, 45])
    correct = f"df = {n - 1}"
    return {
        "topic": TOPIC_T,
        "question": (
            f"A one-sample t procedure is run on a sample of **n = {n}** observations. How many "
            "**degrees of freedom** does it use?"
        ),
        "options": build_options(
            correct,
            [f"df = {n}", f"df = {n - 2}", f"df = {n + 1}", f"df = {max(1, n // 2)}"],
        ),
        "answer": correct,
        "hint": "One degree of freedom is spent estimating the mean.",
        "explanation": (
            f"For a one-sample t procedure, df = n − 1 = {n} − 1 = {n - 1}. You lose one degree "
            "of freedom because x̄ had to be estimated from the same data."
        ),
    }


# ===========================================================================
# Correlation and regression
# ===========================================================================


@generator
def g_describe_r(rng: random.Random) -> Question:
    r = rng.choice([0.95, 0.88, 0.14, 0.09, -0.25, -0.18, -0.91, -0.86])
    strength = "Strong" if abs(r) >= 0.7 else ("Moderate" if abs(r) >= 0.4 else "Weak")
    direction = "positive" if r > 0 else "negative"
    correct = f"{strength}, {direction}"
    all_labels = [
        f"{s}, {d}" for s in ("Strong", "Moderate", "Weak") for d in ("positive", "negative")
    ]
    distractors = [lbl for lbl in all_labels if lbl != correct]
    rng.shuffle(distractors)
    return {
        "topic": TOPIC_REG,
        "question": f"How would you describe a correlation of **r = {r}**?",
        "options": build_options(correct, distractors),
        "answer": correct,
        "hint": "The sign gives the direction; how close |r| is to 1 gives the strength.",
        "explanation": (
            f"r = {r} is {direction} (sign) and |r| = {abs(r)} is close to "
            f"{'1, so the relationship is strong' if abs(r) >= 0.7 else '0, so the relationship is weak' if abs(r) < 0.4 else '0.5, so the relationship is moderate'}. "
            f"So: {correct.lower()}."
        ),
    }


@generator
def g_r_sign_relationship(rng: random.Random) -> Question:
    positive = rng.random() < 0.5
    sign = "positive" if positive else "negative"
    correct = (
        "As one variable increases, the other tends to increase as well"
        if positive
        else "As one variable increases, the other tends to decrease"
    )
    return {
        "topic": TOPIC_REG,
        "question": (
            f"If the correlation between two variables is **{sign}**, what relationship do the "
            "variables have as they change?"
        ),
        "options": build_options(
            correct,
            [
                "As one variable increases, the other tends to increase as well",
                "As one variable increases, the other tends to decrease",
                "The variables change independently of one another",
                "One variable causes the change in the other",
            ],
        ),
        "answer": correct,
        "hint": "The sign of r describes the *direction* the points travel — and says nothing about causation.",
        "explanation": (
            f"A {sign} correlation means the variables move in "
            f"{'the same direction' if positive else 'opposite directions'}. "
            "Correlation describes association only — it never establishes that one variable causes the other."
        ),
    }


@generator
def g_interp_extrap_def(rng: random.Random) -> Question:
    ask_interp = rng.random() < 0.5
    term = "Interpolation" if ask_interp else "Extrapolation"
    correct = (
        "Predicting y for an x value that falls **inside** the range of x values used to build the model"
        if ask_interp
        else "Predicting y for an x value that falls **far outside** the range of x values used to build the model"
    )
    return {
        "topic": TOPIC_REG,
        "question": f"What does **{term.lower()}** mean when using a regression model to predict?",
        "options": build_options(
            correct,
            [
                "Predicting y for an x value that falls **inside** the range of x values used to build the model",
                "Predicting y for an x value that falls **far outside** the range of x values used to build the model",
                "Predicting x from a known value of y",
                "Recomputing the correlation coefficient after removing outliers",
            ],
        ),
        "answer": correct,
        "hint": "'Inter-' means between; 'extra-' means outside.",
        "explanation": (
            "Interpolation predicts within the observed x range and is generally safe. "
            "Extrapolation predicts beyond it and is risky — there is no data to justify that "
            "the same linear relationship still holds out there."
        ),
    }


@generator
def g_interp_extrap_value(rng: random.Random) -> Question:
    low = rng.choice([20, 35, 50, 60])
    high = low + rng.choice([15, 25, 30])
    inside = rng.randint(low + 2, high - 2)
    outside = rng.choice([low - rng.randint(5, 20), high + rng.randint(5, 20)])
    use_inside = rng.random() < 0.5
    value = inside if use_inside else outside
    correct = "Interpolation" if use_inside else "Extrapolation"
    return {
        "topic": TOPIC_REG,
        "question": (
            f"A least-squares model was built from x values ranging from **{low} to {high}**. "
            f"Using the model to predict y when **x = {value}** is an example of what?"
        ),
        "options": build_options(
            correct,
            [
                "Interpolation",
                "Extrapolation",
                "Neither — the model cannot make any prediction",
                "Correlation, not prediction",
            ],
        ),
        "answer": correct,
        "hint": f"Is {value} inside the interval [{low}, {high}]?",
        "explanation": (
            f"x = {value} falls {'inside' if use_inside else 'outside'} the observed range "
            f"[{low}, {high}], so this is {correct.lower()}. "
            + (
                "Predictions inside the range are supported by the data."
                if use_inside
                else "Predictions outside the range assume the linear pattern continues where no data exist, which the model cannot justify."
            )
        ),
    }


@generator
def g_regression_predict(rng: random.Random) -> Question:
    slope = rng.choice([3.52, 0.813, 2.45, -1.75, 4.10, 1.28])
    intercept = rng.choice([-12, 0.14, 5.5, 20, -3.2])
    x = rng.choice([4, 8, 10, 15, 17, 20])
    y = slope * x + intercept
    correct = fmt(y, 2)
    equation = f"ŷ = {slope}x {'−' if intercept < 0 else '+'} {abs(intercept)}"
    return {
        "topic": TOPIC_REG,
        "question": f"A regression model is **{equation}**. Predict y when **x = {x}**.",
        "options": build_options(
            correct,
            [
                fmt(slope * x - intercept, 2),
                fmt(slope + intercept * x, 2),
                fmt(slope * x, 2),
                fmt((slope + intercept) * x, 2),
                fmt(slope * x + intercept + rng.choice([5, -7, 10]), 2),
            ],
        ),
        "answer": correct,
        "hint": f"Substitute x = {x} directly into the equation: multiply by the slope first, then add the intercept.",
        "explanation": (
            f"ŷ = {slope}({x}) {'−' if intercept < 0 else '+'} {abs(intercept)} = "
            f"{fmt(slope * x, 3)} {'−' if intercept < 0 else '+'} {abs(intercept)} = {correct}."
        ),
    }


@generator
def g_regression_slope_meaning(rng: random.Random) -> Question:
    slope = 0.813
    correct = "For each additional kilogram of weight, predicted metabolic rate increases by 0.813 (100 kcal/day)"
    return {
        "topic": TOPIC_REG,
        "question": (
            "For children, metabolic rate (y, in 100 kcal/day) is modeled from weight (x, in kg) "
            f"by **ŷ = {slope}x + 0.14**. What does the **slope** mean in context?"
        ),
        "options": build_options(
            correct,
            [
                "A child weighing 0 kg has a metabolic rate of 0.813 (100 kcal/day)",
                "For each additional 100 kcal/day, weight increases by 0.813 kg",
                "81.3% of the variation in metabolic rate is explained by weight",
                "The correlation between weight and metabolic rate is 0.813",
            ],
        ),
        "answer": correct,
        "hint": "Slope is always 'change in y per one-unit increase in x' — in the units of the problem.",
        "explanation": (
            "The slope is the predicted change in y for a one-unit increase in x: one more kg of "
            "weight predicts 0.813 more units of metabolic rate (100 kcal/day). The intercept "
            "0.14 is the value at x = 0, which is meaningless here, and r is a different quantity entirely."
        ),
    }


@generator
def g_regression_scope(rng: random.Random) -> Question:
    cases = [
        ("a 2nd grader", True),
        ("a 5th grader", True),
        ("a kindergartener", True),
        ("a 9th grader", False),
        ("a college student", False),
        ("an adult", False),
    ]
    case, appropriate = rng.choice(cases)
    correct = (
        f"Appropriate — {case} falls within the population of elementary school kids the model was built on"
        if appropriate
        else f"Not appropriate — {case} falls outside the population of elementary school kids the model was built on"
    )
    return {
        "topic": TOPIC_REG,
        "question": (
            "A regression model predicts the **height of elementary school kids (y)** from their "
            f"**age (x)**. Is it appropriate to use this model to predict the height of **{case}**?"
        ),
        "options": build_options(
            correct,
            [
                f"Appropriate — {case} falls within the population of elementary school kids the model was built on",
                f"Not appropriate — {case} falls outside the population of elementary school kids the model was built on",
                "Appropriate — a regression model can be used for any x value",
                "Not appropriate — regression models can never be used to predict individual values",
            ],
        ),
        "answer": correct,
        "hint": "A model only applies to the population and x-range it was built from.",
        "explanation": (
            f"The model was fit on elementary school children, so predictions for {case} are "
            f"{'interpolation and are justified' if appropriate else 'extrapolation beyond the data and are not justified'}. "
            "Height versus age is not linear forever — growth levels off in adulthood."
        ),
    }


@generator
def g_strongest_correlation(rng: random.Random) -> Question:
    values = rng.sample([0.42, -0.87, 0.65, -0.33, 0.79, -0.94, 0.21, -0.58], 4)
    strongest = max(values, key=abs)
    correct = f"r = {strongest}"
    distractors = [f"r = {v}" for v in values if v != strongest]
    return {
        "topic": TOPIC_REG,
        "question": "Which of the following correlations indicates the **strongest linear relationship**?",
        "options": build_options(correct, distractors),
        "answer": correct,
        "hint": "Strength is about distance from zero — ignore the sign entirely.",
        "explanation": (
            f"Strength is measured by |r|, so r = {strongest} (|r| = {abs(strongest)}) is the "
            "strongest. A negative correlation can be just as strong as a positive one; the sign "
            "only tells you the direction."
        ),
    }


# ===========================================================================
# One-way ANOVA
# ===========================================================================


def _anova_data(rng: random.Random):
    """Generate a small balanced data set and its ANOVA table."""
    k = rng.choice([3, 3, 4])
    n = rng.choice([6, 7, 8])
    separated = rng.random() < 0.5
    base = rng.choice([40, 50, 60, 75])
    spread = rng.choice([8, 10, 12]) if separated else rng.choice([1, 2, 3])
    groups = []
    for g in range(k):
        center = base + g * spread
        groups.append([center + rng.randint(-6, 6) for _ in range(n)])

    total_n = k * n
    all_values = [v for grp in groups for v in grp]
    grand = sum(all_values) / total_n
    means = [sum(g) / len(g) for g in groups]
    ss_bet = sum(len(g) * (m - grand) ** 2 for g, m in zip(groups, means))
    ss_w = sum((v - m) ** 2 for g, m in zip(groups, means) for v in g)
    ss_tot = ss_bet + ss_w
    df_bet = k - 1
    df_w = total_n - k
    ms_bet = ss_bet / df_bet
    ms_w = ss_w / df_w
    f_stat = ms_bet / ms_w
    p_value = f_sf(f_stat, df_bet, df_w)
    return {
        "k": k,
        "n": n,
        "total_n": total_n,
        "ss_bet": ss_bet,
        "ss_w": ss_w,
        "ss_tot": ss_tot,
        "df_bet": df_bet,
        "df_w": df_w,
        "ms_bet": ms_bet,
        "ms_w": ms_w,
        "f": f_stat,
        "p": p_value,
    }


def _anova_table(d: dict, hide: str = "") -> str:
    def cell(name: str, value: str) -> str:
        return "**?**" if name == hide else value

    return (
        "| Source | SS | df | MS | F | p-value |\n"
        "|---|---|---|---|---|---|\n"
        f"| Between groups | {cell('ss_bet', fmt(d['ss_bet']))} | {cell('df_bet', str(d['df_bet']))} "
        f"| {fmt(d['ms_bet'])} | {cell('f', fmt(d['f'], 3))} | {cell('p', fmt(d['p'], 6))} |\n"
        f"| Within groups | {cell('ss_w', fmt(d['ss_w']))} | {cell('df_w', str(d['df_w']))} "
        f"| {fmt(d['ms_w'])} |  |  |\n"
        f"| **Total** | {cell('ss_tot', fmt(d['ss_tot']))} | {cell('df_tot', str(d['total_n'] - 1))} |  |  |  |\n"
    )


@generator
def g_anova_ss(rng: random.Random) -> Question:
    d = _anova_data(rng)
    target = rng.choice(["ss_tot", "ss_bet", "ss_w"])
    labels = {"ss_tot": "SS_TOT", "ss_bet": "SS_BET", "ss_w": "SS_W"}
    correct = fmt(d[target])
    distractors = [
        fmt(abs(d["ss_bet"] - d["ss_w"])),
        fmt(d["ss_tot"] + d["ss_bet"]),
        fmt(d["ms_bet"]),
        fmt(d["ms_w"]),
        fmt({"ss_tot": d["ss_bet"], "ss_bet": d["ss_w"], "ss_w": d["ss_bet"]}[target]),
    ]
    return {
        "topic": TOPIC_ANOVA,
        "question": (
            f"A one-way ANOVA comparing **{d['k']} groups of {d['n']}** produced the output "
            f"below. What is **{labels[target]}**?"
        ),
        "table": _anova_table(d, hide=target),
        "options": build_options(correct, distractors),
        "answer": correct,
        "hint": (
            "The sums of squares partition perfectly: SS_TOT = SS_BET + SS_W. Read the two "
            "values you're given and solve for the third."
        ),
        "explanation": (
            f"SS_BET = {fmt(d['ss_bet'])}, SS_W = {fmt(d['ss_w'])}, and SS_TOT = "
            f"{fmt(d['ss_tot'])}. Total variation splits into variation *between* group means "
            f"and variation *within* groups, so {labels[target]} = {correct}."
        ),
    }


@generator
def g_anova_df(rng: random.Random) -> Question:
    d = _anova_data(rng)
    target = rng.choice(["df_bet", "df_w"])
    label = "d.f._BET" if target == "df_bet" else "d.f._W"
    correct = str(d[target])
    distractors = [
        str(d["df_w"] if target == "df_bet" else d["df_bet"]),
        str(d["total_n"] - 1),
        str(d["k"]),
        str(d["total_n"]),
        str(d[target] + 1),
    ]
    return {
        "topic": TOPIC_ANOVA,
        "question": (
            f"A one-way ANOVA compares **{d['k']} groups with {d['n']} observations each** "
            f"(N = {d['total_n']}). What is **{label}**?"
        ),
        "table": _anova_table(d, hide=target),
        "options": build_options(correct, distractors),
        "answer": correct,
        "hint": "df_BET = k − 1 (number of groups minus one) and df_W = N − k (total observations minus number of groups).",
        "explanation": (
            f"With k = {d['k']} groups and N = {d['total_n']} observations: "
            f"df_BET = k − 1 = {d['df_bet']}, df_W = N − k = {d['df_w']}, and they sum to "
            f"df_TOT = N − 1 = {d['total_n'] - 1}. So {label} = {correct}."
        ),
    }


@generator
def g_anova_f(rng: random.Random) -> Question:
    d = _anova_data(rng)
    correct = fmt(d["f"], 3)
    distractors = [
        fmt(d["ms_w"] / d["ms_bet"], 3),
        fmt(d["ss_bet"] / d["ss_w"], 3),
        fmt(d["ss_bet"] / d["df_bet"], 3),
        fmt(d["ss_tot"] / d["ss_w"], 3),
        fmt(d["f"] * 2, 3),
    ]
    return {
        "topic": TOPIC_ANOVA,
        "question": (
            f"Using the one-way ANOVA output below ({d['k']} groups, N = {d['total_n']}), what is "
            "the **F-statistic**?"
        ),
        "table": _anova_table(d, hide="f"),
        "options": build_options(correct, distractors),
        "answer": correct,
        "hint": "F = MS_BET / MS_W, where each MS is its sum of squares divided by its own degrees of freedom.",
        "explanation": (
            f"MS_BET = SS_BET/df_BET = {fmt(d['ss_bet'])}/{d['df_bet']} = {fmt(d['ms_bet'])}. "
            f"MS_W = SS_W/df_W = {fmt(d['ss_w'])}/{d['df_w']} = {fmt(d['ms_w'])}. "
            f"F = {fmt(d['ms_bet'])}/{fmt(d['ms_w'])} = {correct}. F is a ratio of variation "
            "between groups to variation within groups — the order matters."
        ),
    }


@generator
def g_anova_conclusion(rng: random.Random) -> Question:
    d = _anova_data(rng)
    alpha = rng.choice([0.01, 0.05, 0.10])
    reject = d["p"] < alpha
    if reject:
        correct = "Reject the null — at least one group mean differs from the others"
    else:
        correct = "Fail to reject the null — there is not enough evidence that any group mean differs"
    return {
        "topic": TOPIC_ANOVA,
        "question": (
            f"The one-way ANOVA below was run at the **α = {alpha}** level. What is the conclusion?"
        ),
        "table": _anova_table(d),
        "options": build_options(
            correct,
            [
                "Reject the null — at least one group mean differs from the others",
                "Fail to reject the null — there is not enough evidence that any group mean differs",
                "Reject the null — all of the group means are different from one another",
                "Accept the null — all group means are proven equal",
            ],
        ),
        "answer": correct,
        "hint": f"Compare the p-value in the table with α = {alpha}. Also be careful about how strong a claim ANOVA lets you make.",
        "explanation": (
            f"p = {fmt(d['p'], 6)} is {'less' if reject else 'greater'} than α = {alpha}, so we "
            f"{'reject' if reject else 'fail to reject'} H₀. "
            + (
                "A significant ANOVA says *at least one* mean differs — not that all of them do; "
                "a follow-up test is needed to say which."
                if reject
                else "And remember we never 'accept' the null."
            )
        ),
    }


@generator
def g_anova_hypotheses(rng: random.Random) -> Question:
    correct = "H₀: all population means are equal  vs.  H₁: at least one mean is different"
    return {
        "topic": TOPIC_ANOVA,
        "question": "What are the null and alternative hypotheses for a **one-way ANOVA**?",
        "options": build_options(
            correct,
            [
                "H₀: all population means are equal  vs.  H₁: all of the means are different",
                "H₀: at least one mean is different  vs.  H₁: all means are equal",
                "H₀: all population variances are equal  vs.  H₁: at least one variance is different",
                "H₀: μ = μ₀  vs.  H₁: μ ≠ μ₀",
            ],
        ),
        "answer": correct,
        "hint": "The alternative is deliberately vague — ANOVA detects that *something* differs, not what.",
        "explanation": (
            "H₀: μ₁ = μ₂ = ... = μₖ against H₁: at least one mean is different. Equal variance is "
            "an *assumption* of ANOVA, not the hypothesis being tested, and rejecting H₀ does not "
            "mean every mean differs."
        ),
    }


@generator
def g_anova_assumptions(rng: random.Random) -> Question:
    correct = (
        "At least three independent samples, each from a normally distributed population, "
        "all with the same variance"
    )
    return {
        "topic": TOPIC_ANOVA,
        "question": "Which assumptions are required to run a **one-way ANOVA**?",
        "options": build_options(
            correct,
            [
                "Exactly two independent samples with equal variances",
                "At least three samples, each with a different variance",
                "np ≥ 5 and nq ≥ 5 for each group",
                "The samples must be paired and the population standard deviation known",
            ],
        ),
        "answer": correct,
        "hint": "One of these describes a two-sample test and one describes a proportion test.",
        "explanation": (
            "One-way ANOVA requires three or more samples, independence within and between "
            "samples, approximately normal populations, and equal population variances "
            "(homogeneity of variance). With only two groups you'd run a two-sample t-test instead."
        ),
    }


@generator
def g_anova_when(rng: random.Random) -> Question:
    groups = rng.choice([3, 4, 5, 6])
    correct = f"One-way ANOVA, because there are more than two means to compare at once"
    return {
        "topic": TOPIC_ANOVA,
        "question": (
            f"A researcher wants to know whether the mean score differs across **{groups} "
            "different teaching methods**. Which procedure is appropriate?"
        ),
        "options": build_options(
            correct,
            [
                "A series of two-sample t-tests on every pair of groups",
                "A one-sample z-test for the mean",
                "A z-test for a population proportion",
                "A confidence interval for a single mean",
            ],
        ),
        "answer": correct,
        "hint": "Running many pairwise tests inflates the chance of a false positive somewhere.",
        "explanation": (
            f"With {groups} group means, one-way ANOVA tests them all in a single test that "
            "holds the overall error rate at α. Running all the pairwise t-tests separately "
            "would inflate the chance of at least one Type I error."
        ),
    }


# ===========================================================================
# Bank builder
# ===========================================================================


def build_bank(rng: random.Random) -> List[Question]:
    """Return one freshly randomized instance of every question generator."""
    return [gen(rng) for gen in GENERATORS]
