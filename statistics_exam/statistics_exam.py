"""
PSY 230 Statistics — Practice Midterm Exam (Streamlit)
=====================================================

A randomized 75-question practice exam built from a PSY 230 midterm review sheet.

Features
--------
* 75 questions drawn from a large bank of randomized question generators, so the
  exam is different every time it is taken.
* A "Show Hint" button on every question.
* At the end: overall score, a list of every question answered incorrectly, and a
  full worked explanation of how to answer each one.

Run it with:
    pip install streamlit
    streamlit run statistics_exam.py

No internet, scipy, or numpy required — everything uses the Python standard library
(plus Streamlit itself).
"""

import math
import random
from collections import Counter
from fractions import Fraction

import streamlit as st

EXAM_LENGTH = 30
POINTS_PER_QUESTION = 5

# ---------------------------------------------------------------------------
# Math helpers
# ---------------------------------------------------------------------------


def norm_cdf(z):
    """Area under the standard normal curve to the LEFT of z (no scipy needed)."""
    return 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))


def fmt(x, dp=2):
    """Format a number, dropping trailing .0 for whole numbers."""
    if isinstance(x, float) and x.is_integer():
        return str(int(x))
    return f"{round(x, dp)}"


def population_sd(values):
    n = len(values)
    m = sum(values) / n
    return math.sqrt(sum((v - m) ** 2 for v in values) / n)


def parse_numeric(text):
    """Turn a student's typed answer into a float.

    Accepts decimals ("0.25"), fractions ("9/21"), and percentages ("25%").
    Returns None if it cannot be parsed.
    """
    if text is None:
        return None
    s = str(text).strip().replace(" ", "")
    if s == "":
        return None
    try:
        if s.endswith("%"):
            return float(s[:-1]) / 100.0
        if "/" in s:
            return float(Fraction(s))
        return float(s)
    except (ValueError, ZeroDivisionError):
        return None


# ---------------------------------------------------------------------------
# Question construction helpers
# ---------------------------------------------------------------------------


def make_mc(topic, prompt, correct, distractors, rng, hint, explanation):
    """Build a multiple-choice question dict with shuffled options."""
    choices = [correct] + list(distractors)
    rng.shuffle(choices)
    return {
        "topic": topic,
        "kind": "mc",
        "prompt": prompt,
        "choices": choices,
        "correct": correct,
        "answer_display": correct,
        "hint": hint,
        "explanation": explanation,
    }


def make_numeric(topic, prompt, answer, tol, rng, hint, explanation,
                 input_help="Enter a number. Fractions (like 9/21) and % are accepted."):
    return {
        "topic": topic,
        "kind": "numeric",
        "prompt": prompt,
        "answer": float(answer),
        "tol": float(tol),
        "answer_display": fmt(answer, 4),
        "hint": hint,
        "explanation": explanation,
        "input_help": input_help,
    }


# ---------------------------------------------------------------------------
# Data banks used by several generators
# ---------------------------------------------------------------------------

# Each scenario: description, level of measurement, and data type.
# Convention follows the review sheet: Nominal & Ordinal -> Qualitative;
# Interval & Ratio -> Quantitative.
MEASUREMENT_SCENARIOS = [
    ("the cuisine type of each person's favorite restaurant", "Nominal", "Qualitative"),
    ("the eye color of each student in a class", "Nominal", "Qualitative"),
    ("the brand of car people drive", "Nominal", "Qualitative"),
    ("the ZIP code where each customer lives", "Nominal", "Qualitative"),
    ("the jersey numbers worn by players on a team", "Nominal", "Qualitative"),
    ("each donor's blood type (A, B, AB, O)", "Nominal", "Qualitative"),
    ("the political party each voter is registered with", "Nominal", "Qualitative"),
    ("the type of pet each household owns", "Nominal", "Qualitative"),
    ("a satisfaction rating on a 1-to-5 scale (1 = least, 5 = most satisfied)", "Ordinal", "Qualitative"),
    ("the letter grade (A, B, C, D, F) each student earns", "Ordinal", "Qualitative"),
    ("a movie's star rating from 1 to 5 stars", "Ordinal", "Qualitative"),
    ("T-shirt sizes (Small, Medium, Large, X-Large)", "Ordinal", "Qualitative"),
    ("responses on a Likert scale (Strongly Disagree ... Strongly Agree)", "Ordinal", "Qualitative"),
    ("a hotel's quality rating in stars (1 to 5)", "Ordinal", "Qualitative"),
    ("the class rank of a student (Freshman, Sophomore, Junior, Senior)", "Ordinal", "Qualitative"),
    ("the daily high temperature in degrees Fahrenheit", "Interval", "Quantitative"),
    ("the temperature of a lake in degrees Celsius", "Interval", "Quantitative"),
    ("the calendar year each building was constructed", "Interval", "Quantitative"),
    ("the IQ score of each participant", "Interval", "Quantitative"),
    ("the age (in years) of patients seen in an ER", "Ratio", "Quantitative"),
    ("the height (in inches) of each athlete", "Ratio", "Quantitative"),
    ("the weight (in pounds) of packages shipped", "Ratio", "Quantitative"),
    ("each employee's annual income in dollars", "Ratio", "Quantitative"),
    ("the number of siblings each student has", "Ratio", "Quantitative"),
    ("the distance (in miles) each person commutes", "Ratio", "Quantitative"),
    ("the time (in seconds) it takes runners to finish a race", "Ratio", "Quantitative"),
    ("the number of text messages a person sends in a day", "Ratio", "Quantitative"),
]

QUALITATIVE_GRAPHS = ["a bar chart", "a pie chart", "a Pareto chart"]
QUANTITATIVE_GRAPHS = ["a histogram", "a boxplot", "a dot plot", "a frequency polygon"]

SYMBOLS = [
    ("x̄ (x-bar)", "Statistic", "the sample mean", "a sample"),
    ("μ (mu)", "Parameter", "the population mean", "a population"),
    ("σ (sigma)", "Parameter", "the population standard deviation", "a population"),
    ("s", "Statistic", "the sample standard deviation", "a sample"),
    ("p̂ (p-hat)", "Statistic", "the sample proportion", "a sample"),
    ("p", "Parameter", "the population proportion", "a population"),
]

SAMPLING_SCENARIOS = [
    ("A college is split into Freshman, Sophomore, Junior, and Senior groups, and the "
     "researcher randomly selects 25 students from each group.", "Stratified random sample",
     "The population is divided into groups (strata) and a random sample is taken from EACH stratum."),
    ("A city is divided into neighborhood blocks. Ten blocks are chosen at random and EVERY "
     "household in those blocks is surveyed.", "Cluster sample",
     "The population splits into naturally occurring clusters; whole clusters are chosen at random "
     "and everyone inside the chosen clusters is included."),
    ("A pollster stands at the mall entrance and interviews the first 50 shoppers who walk past.",
     "Sample of convenience",
     "The sample is whoever is easiest to reach — readily available members of the population."),
    ("A quality inspector checks every 20th item that comes off the assembly line.",
     "Systematic sample",
     "The population is in sequential order and every k-th element is selected."),
    ("Every employee's name is put in a hat and 30 names are drawn out.",
     "Simple random sample",
     "Every possible sample of size n has an equal chance of being chosen."),
    ("A researcher separates registered voters into age brackets and randomly samples 40 voters "
     "from within each bracket.", "Stratified random sample",
     "Splitting into groups (strata) and randomly sampling within each is stratified sampling."),
    ("A market researcher randomly selects 8 stores out of a chain and interviews every customer "
     "in those 8 stores that day.", "Cluster sample",
     "Whole groups (clusters) are selected at random and everyone in them is surveyed."),
    ("A teacher surveys students by asking only the friends she runs into in the hallway.",
     "Sample of convenience",
     "Using whoever is easily available is a convenience sample."),
    ("An auditor picks a random starting invoice, then selects every 15th invoice after it.",
     "Systematic sample",
     "Choosing every k-th element in order is a systematic sample."),
    ("A lottery machine draws 6 numbered balls so that every combination is equally likely.",
     "Simple random sample",
     "When every sample of size n is equally likely, it is a simple random sample."),
]

SAMPLING_METHODS = [
    "Simple random sample",
    "Stratified random sample",
    "Cluster sample",
    "Systematic sample",
    "Sample of convenience",
]


# ---------------------------------------------------------------------------
# Question generators. Each takes an rng (random.Random) and returns a question.
# ---------------------------------------------------------------------------


def gen_level_of_measurement(rng):
    desc, level, _dtype = rng.choice(MEASUREMENT_SCENARIOS)
    hint = ("Nominal = unordered labels/categories. Ordinal = ordered categories with no true "
            "spacing. Interval = numeric, ordered, equal spacing, but NO true zero (e.g. temperature). "
            "Ratio = numeric with a true zero (age, height, income, counts).")
    expl = (f"Recording {desc} produces **{level}** data. "
            + {
                "Nominal": "These are names/labels with no natural order.",
                "Ordinal": "These are categories that have a natural order, but the gaps between "
                           "them are not measured/equal.",
                "Interval": "These are numeric with equal spacing but no meaningful (true) zero, "
                            "so ratios don't make sense.",
                "Ratio": "These are numeric with a true zero point, so ratios are meaningful.",
            }[level])
    return make_mc("Levels of measurement",
                   f"We collect data on {desc}. What is the level of measurement?",
                   level, [m for m in ["Nominal", "Ordinal", "Interval", "Ratio"] if m != level],
                   rng, hint, expl)


def gen_data_type(rng):
    desc, _level, dtype = rng.choice(MEASUREMENT_SCENARIOS)
    other = "Quantitative" if dtype == "Qualitative" else "Qualitative"
    hint = ("Qualitative (categorical) data are labels/categories — even when written as numbers. "
            "Quantitative data are true measurements or counts you can do arithmetic on.")
    expl = (f"Recording {desc} produces **{dtype}** data. "
            + ("These are categories/labels, so they are qualitative." if dtype == "Qualitative"
               else "These are measured or counted numbers, so they are quantitative."))
    return make_mc("Qualitative vs. quantitative",
                   f"We collect data on {desc}. Is this data qualitative or quantitative?",
                   dtype, [other], rng, hint, expl)


def gen_graph_choice(rng):
    desc, _level, dtype = rng.choice(MEASUREMENT_SCENARIOS)
    if dtype == "Qualitative":
        correct = rng.choice(QUALITATIVE_GRAPHS)
        distractors = rng.sample(QUANTITATIVE_GRAPHS, 3)
        why = ("Qualitative (categorical) data are best shown with bar charts, pie charts, or "
               "Pareto charts.")
    else:
        correct = rng.choice(QUANTITATIVE_GRAPHS)
        distractors = rng.sample(QUALITATIVE_GRAPHS, 3)
        why = ("Quantitative data are best shown with histograms, boxplots, dot plots, or "
               "frequency polygons.")
    hint = ("First decide if the data are qualitative (categories) or quantitative (measurements). "
            "Qualitative -> bar/pie/Pareto. Quantitative -> histogram/boxplot/dot plot/polygon.")
    expl = f"This is {dtype.lower()} data. {why} So **{correct}** is appropriate."
    return make_mc("Choosing a graph",
                   f"We collect data on {desc}. Which graphical summary is most appropriate?",
                   correct, distractors, rng, hint, expl)


def gen_symbol(rng):
    sym, role, meaning, group = rng.choice(SYMBOLS)
    other = "Statistic" if role == "Parameter" else "Parameter"
    hint = ("A PARAMETER describes a whole POPULATION (Greek letters: μ, σ, p). "
            "A STATISTIC describes a SAMPLE (Roman letters: x̄, s, p̂).")
    expl = (f"The symbol {sym} stands for {meaning}, which describes {group}. "
            f"A number describing {group} is a **{role.lower()}**.")
    return make_mc("Parameter vs. statistic",
                   f"Does the symbol {sym} represent a parameter or a statistic?",
                   role, [other], rng, hint, expl)


def gen_param_stat_concept(rng):
    correct = ("A parameter describes a population; a statistic describes a sample.")
    distractors = [
        "A parameter describes a sample; a statistic describes a population.",
        "A parameter is always larger than a statistic.",
        "A parameter is a graph; a statistic is a table.",
    ]
    hint = "Think about which one comes from the whole population and which from a sample."
    expl = ("A **parameter** is a numerical description (mean, standard deviation, etc.) of a "
            "**population**. A **statistic** is a numerical description of a **sample**. We use "
            "sample statistics to estimate population parameters.")
    return make_mc("Parameter vs. statistic",
                   "What is the correct difference between a parameter and a statistic?",
                   correct, distractors, rng, hint, expl)


def gen_sampling(rng):
    scenario, method, why = rng.choice(SAMPLING_SCENARIOS)
    distractors = [m for m in SAMPLING_METHODS if m != method]
    rng.shuffle(distractors)
    hint = ("Stratified = random sample from EVERY group. Cluster = pick whole groups at random, "
            "survey everyone in them. Systematic = every k-th one. Convenience = whoever is handy. "
            "Simple random = every sample equally likely.")
    expl = f"{why} This is a **{method}**."
    return make_mc("Sampling methods",
                   f"Which sampling method is described?\n\n> {scenario}",
                   method, distractors[:3], rng, hint, expl)


def gen_skew_meanmedian(rng):
    kind = rng.choice(["right", "left", "symmetric"])
    if kind == "right":
        desc = "skewed to the right (positively skewed)"
        correct = "The mean is greater than the median"
        why = ("A right skew has a long tail of large values on the right. Those big values pull "
               "the mean up above the median.")
    elif kind == "left":
        desc = "skewed to the left (negatively skewed)"
        correct = "The mean is less than the median"
        why = ("A left skew has a long tail of small values on the left. Those small values pull "
               "the mean down below the median.")
    else:
        desc = "approximately symmetric"
        correct = "The mean is approximately equal to the median"
        why = "In a symmetric distribution the mean and median sit at roughly the same center."
    distractors = [c for c in [
        "The mean is greater than the median",
        "The mean is less than the median",
        "The mean is approximately equal to the median",
    ] if c != correct]
    hint = ("The tail pulls the mean. Long tail on the right -> mean > median. Long tail on the "
            "left -> mean < median. Symmetric -> mean ≈ median.")
    return make_mc("Skewness & center",
                   f"A distribution is {desc}. What is the relationship between the mean and median?",
                   correct, distractors, rng, hint, why)


def gen_skew_from_shape(rng):
    kind = rng.choice(["right", "left", "symmetric"])
    shape = {
        "right": "a long tail stretching toward the larger values on the right",
        "left": "a long tail stretching toward the smaller values on the left",
        "symmetric": "a roughly mirror-image shape with both tails about equal",
    }[kind]
    correct = {"right": "Skewed right", "left": "Skewed left", "symmetric": "Symmetric"}[kind]
    distractors = [c for c in ["Skewed right", "Skewed left", "Symmetric"] if c != correct]
    hint = "A distribution is skewed in the direction of its LONG tail."
    expl = (f"A histogram with {shape} is **{correct.lower()}**. Remember: the skew is named for "
            "the side with the long tail.")
    return make_mc("Skewness",
                   f"A histogram has {shape}. How would you describe its shape?",
                   correct, distractors, rng, hint, expl)


def gen_class_midpoint(rng):
    lower = rng.randint(10, 80)
    width = rng.choice([5, 7, 8, 10, 11, 12])
    upper = lower + width
    mid = (lower + upper) / 2
    hint = "Class midpoint = (lower boundary + upper boundary) / 2."
    expl = (f"Midpoint = (lower + upper) / 2 = ({lower} + {upper}) / 2 = {fmt(lower + upper)} / 2 "
            f"= **{fmt(mid)}**.")
    return make_numeric("Class midpoint",
                        f"A frequency class runs from {lower} to {upper}. What is the midpoint of "
                        "this class?",
                        mid, 0.05, rng, hint, expl)


def gen_proportion_histogram(rng):
    width = rng.choice([5, 7, 10])
    start = rng.choice([0, width])
    n_classes = rng.randint(4, 6)
    freqs = [rng.randint(1, 9) for _ in range(n_classes)]
    edges = [start + width * i for i in range(n_classes + 1)]
    total = sum(freqs)

    # Build a little text histogram for context.
    rows = []
    for i, f in enumerate(freqs):
        rows.append(f"| {edges[i]}–{edges[i+1]} | {f} | {'█' * f} |")
    table = "| Class | Freq | |\n|---|---|---|\n" + "\n".join(rows)

    direction = rng.choice(["at or above", "below"])
    if direction == "at or above":
        boundary = edges[rng.randint(1, n_classes - 1)]
        favorable = sum(f for i, f in enumerate(freqs) if edges[i] >= boundary)
        expl_line = (f"Add the frequencies of every class starting at {boundary} and up: "
                     f"{favorable}. Divide by the total ({total}).")
    else:
        boundary = edges[rng.randint(1, n_classes - 1)]
        favorable = sum(f for i, f in enumerate(freqs) if edges[i + 1] <= boundary)
        expl_line = (f"Add the frequencies of every class that ends at or before {boundary}: "
                     f"{favorable}. Divide by the total ({total}).")
    prop = favorable / total
    hint = ("Proportion = (frequency in the classes you want) ÷ (total of ALL frequencies). "
            "First add up every bar's height to get the total.")
    expl = (f"{expl_line}\n\nProportion = {favorable}/{total} = **{fmt(prop, 4)}** "
            f"(≈ {round(prop*100, 1)}%).")
    prompt = (f"Use the frequency distribution below.\n\n{table}\n\nWhat proportion of the data "
              f"falls **{direction} {boundary}**?")
    return make_numeric("Reading a histogram", prompt, prop, 0.02, rng, hint, expl)


def _random_dataset(rng, n=None, lo=1, hi=12):
    n = n or rng.randint(5, 8)
    return [rng.randint(lo, hi) for _ in range(n)]


def gen_mean(rng):
    data = _random_dataset(rng)
    m = sum(data) / len(data)
    hint = "Mean = (add up all the values) ÷ (how many values there are)."
    expl = (f"Sum = {sum(data)}, count = {len(data)}. Mean = {sum(data)}/{len(data)} = "
            f"**{fmt(m, 3)}**.")
    return make_numeric("Mean",
                        f"Find the mean of this data set: {', '.join(map(str, data))}.\n\n"
                        "(Round to 3 decimals if needed.)",
                        m, 0.02, rng, hint, expl)


def gen_median(rng):
    data = _random_dataset(rng)
    s = sorted(data)
    n = len(s)
    if n % 2 == 1:
        med = s[n // 2]
        step = f"The middle value of the {n} sorted numbers is {med}."
    else:
        a, b = s[n // 2 - 1], s[n // 2]
        med = (a + b) / 2
        step = f"With {n} values, average the two middle numbers: ({a} + {b})/2 = {fmt(med)}."
    hint = "Sort the numbers first. The median is the middle value (average the two middle if even count)."
    expl = f"Sorted: {', '.join(map(str, s))}. {step} Median = **{fmt(med)}**."
    return make_numeric("Median",
                        f"Find the median of this data set: {', '.join(map(str, data))}.",
                        med, 0.01, rng, hint, expl)


def gen_mode(rng):
    # Build data with a clear single mode most of the time.
    base = _random_dataset(rng, n=rng.randint(5, 7), lo=1, hi=8)
    repeat = rng.choice(base)
    data = base + [repeat, repeat]
    rng.shuffle(data)
    counts = Counter(data)
    maxc = max(counts.values())
    modes = sorted(v for v, c in counts.items() if c == maxc)
    if maxc == 1:
        mode_answer = "No mode"
    elif len(modes) == 1:
        mode_answer = str(modes[0])
    else:
        mode_answer = " and ".join(map(str, modes))
    mean_val = fmt(sum(data) / len(data), 1)
    distractors = {"No mode", mean_val, str(sorted(data)[len(data) // 2])}
    distractors.discard(mode_answer)
    distractors = list(distractors)
    while len(distractors) < 3:
        cand = str(rng.randint(1, 8))
        if cand != mode_answer and cand not in distractors:
            distractors.append(cand)
    hint = "The mode is the value that appears most often. There can be one, several, or no mode."
    expl = (f"Counts: {dict(sorted(counts.items()))}. The most frequent value(s) give a mode of "
            f"**{mode_answer}**.")
    return make_mc("Mode",
                   f"Find the mode of this data set: {', '.join(map(str, data))}.",
                   mode_answer, distractors[:3], rng, hint, expl)


def gen_outlier_effect(rng):
    data = sorted(_random_dataset(rng, n=5, lo=2, hi=10))
    big = data[-1] + rng.randint(20, 40)
    correct = "Only the mean"
    distractors = ["Only the median", "Only the mode", "The mean, median, and mode equally"]
    hint = ("The mean uses every value, so a big outlier moves it a lot. The median (position) and "
            "mode (most frequent) barely notice a single extreme value.")
    expl = (f"If the largest value in {data} jumps to {big}, the **mean** changes the most because "
            "it incorporates every data point. The median and mode are resistant to outliers, so "
            "they stay essentially the same.")
    return make_mc("Outliers & center",
                   f"In the data set {', '.join(map(str, data))}, the largest value is changed to "
                   f"{big}. Which measure of center is affected the MOST?",
                   correct, distractors, rng, hint, expl)


def gen_compare_sd(rng):
    center = rng.randint(10, 30)
    tight = [center + rng.choice([-1, 0, 1]) for _ in range(5)]
    wide = [center + rng.choice([-15, -8, 0, 9, 16]) for _ in range(5)]
    sd_tight, sd_wide = population_sd(tight), population_sd(wide)
    if rng.random() < 0.5:
        set1, set2 = tight, wide
        sd1, sd2 = sd_tight, sd_wide
    else:
        set1, set2 = wide, tight
        sd1, sd2 = sd_wide, sd_tight
    ask_larger = rng.random() < 0.5
    if ask_larger:
        correct = "Set 1" if sd1 > sd2 else "Set 2"
        word = "larger"
    else:
        correct = "Set 1" if sd1 < sd2 else "Set 2"
        word = "smaller"
    spread_set = "Set 1" if sd1 > sd2 else "Set 2"
    hint = ("You don't have to compute it. The set whose values are more spread out from each other "
            "has the larger standard deviation; the more tightly clustered set has the smaller one.")
    expl = (f"Set 1 = {set1}, Set 2 = {set2}. {spread_set} is more spread out, so it has the larger "
            f"standard deviation. Therefore the {word} standard deviation belongs to **{correct}**.")
    return make_mc("Comparing spread",
                   f"Which set has the **{word}** standard deviation?\n\n"
                   f"- Set 1: {', '.join(map(str, set1))}\n- Set 2: {', '.join(map(str, set2))}",
                   correct, ["Set 1" if correct == "Set 2" else "Set 2", "They are equal"],
                   rng, hint, expl)


def gen_die_probability(rng):
    kind = rng.choice(["exact", "even", "odd", "less", "greater", "atleast"])
    if kind == "exact":
        k = rng.randint(1, 6)
        favorable = [k]
        desc = f"the number {k}"
    elif kind == "even":
        favorable = [2, 4, 6]
        desc = "an even number"
    elif kind == "odd":
        favorable = [1, 3, 5]
        desc = "an odd number"
    elif kind == "less":
        k = rng.randint(2, 6)
        favorable = [x for x in range(1, 7) if x < k]
        desc = f"a number less than {k}"
    elif kind == "greater":
        k = rng.randint(1, 5)
        favorable = [x for x in range(1, 7) if x > k]
        desc = f"a number greater than {k}"
    else:
        k = rng.randint(2, 6)
        favorable = [x for x in range(1, 7) if x >= k]
        desc = f"a number of at least {k}"
    prob = len(favorable) / 6
    hint = ("Probability = (number of favorable outcomes) / (total outcomes). A die has 6 equally "
            "likely outcomes: 1, 2, 3, 4, 5, 6.")
    expl = (f"Favorable outcomes: {{{', '.join(map(str, favorable))}}} — that's {len(favorable)} "
            f"of 6. Probability = {len(favorable)}/6 = **{fmt(prob, 4)}**.")
    return make_numeric("Basic probability",
                        f"Roll a fair six-sided die. What is the probability of rolling {desc}?",
                        prob, 0.02, rng, hint, expl)


def gen_independence_and(rng):
    pa = rng.choice([0.2, 0.25, 0.3, 0.4, 0.5, 0.6])
    pb = rng.choice([0.3, 0.4, 0.5, 0.6, 0.7, 0.8])
    ans = pa * pb
    hint = "For INDEPENDENT events, P(A and B) = P(A) × P(B) — just multiply them."
    expl = (f"Because A and B are independent, P(A and B) = P(A)×P(B) = {pa}×{pb} = "
            f"**{fmt(ans, 4)}**.")
    return make_numeric("Independence",
                        f"Events A and B are independent with P(A) = {pa} and P(B) = {pb}. "
                        "What is P(A and B)?",
                        ans, 0.005, rng, hint, expl)


def gen_conditional_independent(rng):
    pa = rng.choice([0.2, 0.3, 0.4, 0.5, 0.6, 0.7])
    pb = rng.choice([0.3, 0.5, 0.6, 0.8])
    hint = ("When A and B are independent, knowing B tells you nothing about A, so P(A|B) = P(A).")
    expl = (f"Independence means B has no effect on A, so P(A|B) = P(A) = **{pa}**. "
            "(The value of P(B) is not needed here.)")
    return make_numeric("Conditional probability",
                        f"Events A and B are independent with P(A) = {pa} and P(B) = {pb}. "
                        "What is P(A|B)?",
                        pa, 0.005, rng, hint, expl)


def gen_multi_trial(rng):
    pct = rng.choice([20, 25, 30, 34.4, 40, 45, 60])
    p = pct / 100
    k = rng.choice([2, 3])
    which = rng.choice(["all", "none", "single_yes", "single_no"])
    people = "people" if k > 1 else "person"
    context = rng.choice([
        (f"{pct}% of people in the US have type B+ blood", "has type B+ blood"),
        (f"{pct}% of households bring in $100,000 or more", "brings in $100,000+"),
        (f"{pct}% of shoppers use a loyalty card", "uses a loyalty card"),
    ])
    setup, trait = context
    if which == "single_yes":
        ans = p
        q = f"What is the probability that a single individual {trait}?"
        hint = "The probability for one individual is just the given percentage written as a decimal."
        expl = f"P(one {trait}) = {pct}% = **{fmt(p, 4)}**."
    elif which == "single_no":
        ans = 1 - p
        q = f"What is the probability that a single individual does NOT {trait.replace('has','have').replace('brings','bring').replace('uses','use')}?"
        hint = "P(not the event) = 1 - P(event)."
        expl = f"P(not) = 1 - {p} = **{fmt(1 - p, 4)}**."
    elif which == "all":
        ans = p ** k
        q = (f"If we randomly sample {k} unrelated {people}, what is the probability that ALL {k} "
             f"{'people ' + trait.replace('has','have').replace('brings','bring').replace('uses','use') if k>1 else trait}?")
        hint = ("Independent events: multiply. P(all) = p × p × ... (one factor of p per "
                "person).")
        expl = f"P(all {k}) = {p}^{k} = **{fmt(p ** k, 4)}**."
    else:  # none
        ans = (1 - p) ** k
        q = (f"If we randomly sample {k} unrelated {people}, what is the probability that NONE of "
             f"them {trait.replace('has','have').replace('brings','bring').replace('uses','use')}?")
        hint = "First find P(not) = 1 - p for one person, then multiply that k times."
        expl = f"P(none) = (1 - {p})^{k} = {fmt(1 - p)}^{k} = **{fmt((1 - p) ** k, 4)}**."
    prompt = f"Suppose {setup}. {q}"
    return make_numeric("Multiple independent trials", prompt, ans, 0.005, rng, hint, expl)


def gen_z_area_left(rng):
    z = round(rng.uniform(-2.5, 2.5), 2)
    ans = norm_cdf(z)
    hint = ("Area to the LEFT of z is exactly what the standard normal (Z) table gives you. Look up "
            "z directly.")
    expl = f"P(Z < {z}) is the table value at z = {z}, which is **{fmt(ans, 4)}**."
    return make_numeric("Normal curve areas",
                        f"Find the area under the standard normal curve to the LEFT of Z = {z}.",
                        ans, 0.01, rng, hint, expl,
                        input_help="Enter a probability between 0 and 1 (round to 4 decimals).")


def gen_z_area_right(rng):
    z = round(rng.uniform(-2.5, 2.5), 2)
    ans = 1 - norm_cdf(z)
    hint = ("The table gives area to the LEFT. Area to the RIGHT = 1 - (table value). Subtract from 1.")
    expl = (f"P(Z > {z}) = 1 - P(Z < {z}) = 1 - {fmt(norm_cdf(z), 4)} = **{fmt(ans, 4)}**.")
    return make_numeric("Normal curve areas",
                        f"Find the area under the standard normal curve to the RIGHT of Z = {z}.",
                        ans, 0.01, rng, hint, expl,
                        input_help="Enter a probability between 0 and 1 (round to 4 decimals).")


def gen_z_area_between(rng):
    z1 = round(rng.uniform(-2.4, 0.0), 2)
    z2 = round(rng.uniform(z1 + 0.3, 2.4), 2)
    ans = norm_cdf(z2) - norm_cdf(z1)
    hint = ("Area between = (table value at the bigger z) - (table value at the smaller z). Look up "
            "both, then subtract.")
    expl = (f"P({z1} < Z < {z2}) = P(Z<{z2}) - P(Z<{z1}) = {fmt(norm_cdf(z2), 4)} - "
            f"{fmt(norm_cdf(z1), 4)} = **{fmt(ans, 4)}**.")
    return make_numeric("Normal curve areas",
                        f"Find the area under the standard normal curve between Z = {z1} and "
                        f"Z = {z2}.",
                        ans, 0.01, rng, hint, expl,
                        input_help="Enter a probability between 0 and 1 (round to 4 decimals).")


def gen_z_score(rng):
    mu = rng.choice([16, 32, 50, 100, 12, 20])
    sigma = rng.choice([0.2, 1.1, 1.4, 2, 5, 15])
    x = round(mu + rng.choice([-2.5, -1.5, -0.5, 0.5, 1.5, 2.5]) * sigma, 2)
    z = (x - mu) / sigma
    hint = "Z = (x - mean) / standard deviation."
    expl = f"Z = (x - μ)/σ = ({x} - {mu})/{sigma} = **{fmt(z, 3)}**."
    return make_numeric("Z-scores",
                        f"A process has a mean of {mu} and a standard deviation of {sigma}. "
                        f"Find the Z-score for a value of {x}.",
                        z, 0.05, rng, hint, expl,
                        input_help="Enter the Z-score (round to 2-3 decimals).")


def gen_z_extreme(rng):
    mu = rng.choice([16, 50, 100, 20])
    sigma = rng.choice([0.2, 2, 5, 15])
    mults = rng.sample([-3.0, -2.0, -1.0, 0.5, 1.0, 2.5], 4)
    vals = [round(mu + m * sigma, 2) for m in mults]
    zs = {v: (v - mu) / sigma for v in vals}
    correct = max(vals, key=lambda v: abs(zs[v]))
    hint = ("Convert each value to a Z-score, Z = (x - mean)/SD. The MOST extreme value is the one "
            "with the largest Z-score in absolute value (furthest from 0).")
    detail = "; ".join(f"{v} → Z={fmt(zs[v], 2)}" for v in vals)
    expl = (f"Z-scores: {detail}. The one furthest from 0 is Z = {fmt(zs[correct], 2)}, so "
            f"**{correct}** is the most extreme value.")
    return make_mc("Z-scores",
                   f"A process has mean {mu} and standard deviation {sigma}. Which of these values "
                   "is the MOST extreme?",
                   str(correct), [str(v) for v in vals if v != correct], rng, hint, expl)


def gen_normal_prob(rng):
    mu = rng.choice([28, 50, 100, 500, 75])
    sigma = rng.choice([5, 7, 10, 15, 20])
    x = mu + rng.choice([-2, -1, 1, 1.5, 2]) * sigma
    x = round(x, 1)
    tail = rng.choice(["greater", "less"])
    z = (x - mu) / sigma
    if tail == "greater":
        ans = 1 - norm_cdf(z)
        expl = (f"Z = ({x} - {mu})/{sigma} = {fmt(z, 2)}. P(X > {x}) = P(Z > {fmt(z, 2)}) "
                f"= 1 - {fmt(norm_cdf(z), 4)} = **{fmt(ans, 4)}**.")
        q = f"What is the probability that X is GREATER than {x}?"
    else:
        ans = norm_cdf(z)
        expl = (f"Z = ({x} - {mu})/{sigma} = {fmt(z, 2)}. P(X < {x}) = P(Z < {fmt(z, 2)}) "
                f"= **{fmt(ans, 4)}**.")
        q = f"What is the probability that X is LESS than {x}?"
    hint = ("Convert to a Z-score first: Z = (x - mean)/SD. Then use the normal table. 'Less than' "
            "= table value; 'greater than' = 1 - table value.")
    return make_numeric("Normal probability",
                        f"A quantity X follows a Normal distribution with mean {mu} and standard "
                        f"deviation {sigma}. {q}",
                        ans, 0.015, rng, hint, expl,
                        input_help="Enter a probability between 0 and 1 (round to 4 decimals).")


def gen_empirical_rule(rng):
    k = rng.choice([1, 2, 3])
    pct = {1: "68%", 2: "95%", 3: "99.7%"}[k]
    distract = [v for v in ["68%", "95%", "99.7%", "50%"] if v != pct][:3]
    hint = ("Empirical rule for bell-shaped data: about 68% within 1 SD, 95% within 2 SD, and "
            "99.7% within 3 SD of the mean.")
    expl = (f"For a bell-shaped (normal) distribution, approximately **{pct}** of the data fall "
            f"within {k} standard deviation(s) of the mean.")
    return make_mc("Empirical rule",
                   f"For a bell-shaped distribution, approximately what percent of the data falls "
                   f"within {k} standard deviation(s) of the mean?",
                   pct, distract, rng, hint, expl)


def gen_clt(rng):
    correct = ("As the sample size grows, the sampling distribution of the sample mean becomes "
               "approximately Normal, centered at μ with standard error σ/√n.")
    distractors = [
        "The data in any sample will always be perfectly Normal, no matter the sample size.",
        "Larger samples make the population standard deviation grow.",
        "The sample mean always equals the population mean exactly.",
    ]
    hint = ("The Central Limit Theorem is about the distribution of the sample MEAN, not the raw "
            "data. For n ≥ 30 it is approximately Normal.")
    expl = ("The **Central Limit Theorem** says that for a sufficiently large sample (usually "
            "n ≥ 30), the distribution of the sample mean x̄ is approximately Normal, with "
            "mean μ and standard deviation (standard error) σ/√n — regardless of "
            "the shape of the original population.")
    return make_mc("Central Limit Theorem",
                   "What does the Central Limit Theorem tell us?",
                   correct, distractors, rng, hint, expl)


def gen_z_sample_mean(rng):
    mu = rng.choice([16, 32, 50, 100, 500])
    sigma = rng.choice([1.1, 1.4, 2, 5, 12])
    n = rng.choice([16, 25, 36, 49, 64, 100])
    se = sigma / math.sqrt(n)
    xbar = round(mu + rng.choice([-2, -1.5, 1, 1.5, 2, 3]) * se, 2)
    z = (xbar - mu) / se
    hint = ("For a sample MEAN, use the standard error in the denominator: "
            "Z = (x̄ - μ) / (σ/√n).")
    expl = (f"Standard error = σ/√n = {sigma}/√{n} = {fmt(se, 4)}. "
            f"Z = (x̄ - μ)/SE = ({xbar} - {mu})/{fmt(se, 4)} = **{fmt(z, 3)}**.")
    return make_numeric("Sampling distribution",
                        f"A process has population mean {mu} and standard deviation {sigma}. "
                        f"We take a sample of n = {n}. Find the Z-score for a sample mean of {xbar}.",
                        z, 0.05, rng, hint, expl,
                        input_help="Enter the Z-score (round to 2-3 decimals).")


def gen_se_vs_n(rng):
    correct = "It decreases"
    distractors = ["It increases", "It stays the same", "It becomes negative"]
    hint = "Standard error = σ/√n. Because n is under a square root in the denominator, "\
           "a bigger n makes the whole thing smaller."
    expl = ("Standard error is σ/√n. As the sample size n grows, the denominator grows, so "
            "the standard error **decreases**. Larger samples give more precise estimates.")
    return make_mc("Standard error",
                   "As the sample size increases, what happens to the standard error of the mean?",
                   correct, distractors, rng, hint, expl)


# Weighted plan: (generator, how many to aim for). Sums to more than 75 so we can
# sample a balanced, varied 75.
GENERATOR_PLAN = [
    (gen_level_of_measurement, 6),
    (gen_data_type, 4),
    (gen_graph_choice, 4),
    (gen_symbol, 4),
    (gen_param_stat_concept, 2),
    (gen_sampling, 6),
    (gen_skew_meanmedian, 3),
    (gen_skew_from_shape, 3),
    (gen_class_midpoint, 3),
    (gen_proportion_histogram, 4),
    (gen_mean, 3),
    (gen_median, 3),
    (gen_mode, 3),
    (gen_outlier_effect, 2),
    (gen_compare_sd, 3),
    (gen_die_probability, 4),
    (gen_independence_and, 3),
    (gen_conditional_independent, 2),
    (gen_multi_trial, 4),
    (gen_z_area_left, 2),
    (gen_z_area_right, 2),
    (gen_z_area_between, 2),
    (gen_z_score, 2),
    (gen_z_extreme, 2),
    (gen_normal_prob, 3),
    (gen_empirical_rule, 2),
    (gen_clt, 1),
    (gen_z_sample_mean, 3),
    (gen_se_vs_n, 1),
]


def build_exam(seed):
    """Generate a fresh, de-duplicated 75-question exam for the given seed."""
    rng = random.Random(seed)
    pool = []
    for gen, count in GENERATOR_PLAN:
        pool.extend([gen] * count)
    rng.shuffle(pool)

    exam, seen = [], set()
    attempts = 0
    i = 0
    while len(exam) < EXAM_LENGTH and attempts < EXAM_LENGTH * 40:
        gen = pool[i % len(pool)]
        i += 1
        attempts += 1
        q = gen(rng)
        if q["prompt"] in seen:
            continue
        seen.add(q["prompt"])
        exam.append(q)
    rng.shuffle(exam)
    return exam


# ---------------------------------------------------------------------------
# Grading
# ---------------------------------------------------------------------------


def grade(question, raw_answer):
    """Return (is_correct, display_of_student_answer)."""
    if question["kind"] == "mc":
        if raw_answer is None:
            return False, "(no answer)"
        return raw_answer == question["correct"], raw_answer
    # numeric
    val = parse_numeric(raw_answer)
    if val is None:
        return False, "(no answer)" if not raw_answer else f"{raw_answer} (not a number)"
    return abs(val - question["answer"]) <= question["tol"], str(raw_answer)


# ---------------------------------------------------------------------------
# Streamlit app
# ---------------------------------------------------------------------------


def init_state():
    if "seed" not in st.session_state:
        st.session_state.seed = random.randint(1, 10_000_000)
    if "exam" not in st.session_state:
        st.session_state.exam = build_exam(st.session_state.seed)
    if "submitted" not in st.session_state:
        st.session_state.submitted = False


def new_exam():
    st.session_state.seed = random.randint(1, 10_000_000)
    st.session_state.exam = build_exam(st.session_state.seed)
    st.session_state.submitted = False
    # Clear any stored answers.
    for key in list(st.session_state.keys()):
        if key.startswith("ans_"):
            del st.session_state[key]


def main():
    st.set_page_config(page_title="PSY 230 Practice Exam", page_icon="📊", layout="centered")
    init_state()

    st.title("📊 PSY 230 — Statistics Practice Exam")
    st.caption(f"{EXAM_LENGTH} randomized questions worth {POINTS_PER_QUESTION} points each "
               f"({EXAM_LENGTH * POINTS_PER_QUESTION} points total). New numbers and new questions "
               "every time. Every question has a hint. You get a full explanation for anything you miss.")

    with st.sidebar:
        st.header("Controls")
        st.write(f"**Exam #{st.session_state.seed}**")
        if st.button("🔄 New random exam", use_container_width=True):
            new_exam()
            st.rerun()
        exam = st.session_state.exam
        answered = sum(
            1 for i in range(len(exam))
            if st.session_state.get(f"ans_{i}") not in (None, "")
        )
        st.progress(answered / len(exam), text=f"Answered {answered} / {len(exam)}")
        st.divider()
        st.markdown(
            "**Tips**\n\n"
            "- Fractions like `9/21` and percentages like `25%` are accepted on numeric "
            "questions.\n"
            "- Normal-curve areas: round to about 4 decimals.\n"
            "- Use the hint if you get stuck — it won't cost you points."
        )

    exam = st.session_state.exam

    # ---- Render the exam ----
    for i, q in enumerate(exam):
        st.markdown(f"### Question {i + 1}")
        st.caption(f"Topic: {q['topic']}")
        st.markdown(q["prompt"])

        key = f"ans_{i}"
        disabled = st.session_state.submitted
        if q["kind"] == "mc":
            st.radio("Select your answer:", q["choices"], key=key, index=None,
                     disabled=disabled, label_visibility="collapsed")
        else:
            st.text_input(q.get("input_help", "Your answer:"), key=key, disabled=disabled)

        with st.expander("💡 Show Hint"):
            st.info(q["hint"])

        # After submission, show inline correctness + explanation.
        if st.session_state.submitted:
            is_correct, shown = grade(q, st.session_state.get(key))
            if is_correct:
                st.success(f"✅ Correct (+{POINTS_PER_QUESTION} pts) — your answer: {shown}")
            else:
                st.error(f"❌ Incorrect (0 / {POINTS_PER_QUESTION} pts) — your answer: {shown}  \n"
                         f"**Correct answer: {q['answer_display']}**")
                st.markdown(f"**How to solve it:** {q['explanation']}")
        st.divider()

    # ---- Submit / results ----
    if not st.session_state.submitted:
        if st.button("✅ Submit exam and see my score", type="primary",
                     use_container_width=True):
            st.session_state.submitted = True
            st.rerun()
    else:
        results = [grade(q, st.session_state.get(f"ans_{i}")) for i, q in enumerate(exam)]
        correct_count = sum(1 for c, _ in results if c)
        points = correct_count * POINTS_PER_QUESTION
        total_points = len(exam) * POINTS_PER_QUESTION
        pct = correct_count / len(exam) * 100

        st.header("📋 Your Results")
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Points", f"{points} / {total_points}")
        c2.metric("Questions", f"{correct_count} / {len(exam)}")
        c3.metric("Percentage", f"{pct:.1f}%")
        letter = ("A" if pct >= 90 else "B" if pct >= 80 else "C" if pct >= 70
                  else "D" if pct >= 60 else "F")
        c4.metric("Letter grade", letter)

        if pct == 100:
            st.balloons()
            st.success("Perfect score! 🎉")
        elif pct >= 70:
            st.success("Nice work — solid pass. Review the misses below to lock it in.")
        else:
            st.warning("Keep practicing. Focus on the topics you missed below.")

        wrong = [(i, exam[i]) for i, (c, _) in enumerate(results) if not c]
        if wrong:
            st.subheader(f"❌ Questions to review ({len(wrong)})")
            # Group misses by topic so she can see weak areas.
            by_topic = Counter(q["topic"] for _, q in wrong)
            st.markdown("**Missed by topic:** "
                        + ", ".join(f"{t} ({n})" for t, n in by_topic.most_common()))
            st.divider()
            for i, q in wrong:
                _, shown = results[i]
                st.markdown(f"**Question {i + 1} — {q['topic']}**")
                st.markdown(q["prompt"])
                st.markdown(f"- Your answer: {shown}")
                st.markdown(f"- ✅ Correct answer: **{q['answer_display']}**")
                st.markdown(f"- **How to solve it:** {q['explanation']}")
                st.divider()
        else:
            st.subheader("🌟 You got every question right!")

        cola, colb = st.columns(2)
        if cola.button("🔁 Retake (same questions)", use_container_width=True):
            st.session_state.submitted = False
            st.rerun()
        if colb.button("🆕 New random exam", type="primary", use_container_width=True):
            new_exam()
            st.rerun()


if __name__ == "__main__":
    main()
