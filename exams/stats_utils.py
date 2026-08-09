"""Pure-Python distribution helpers used by the PSY 230 question bank.

Only the standard library is used so the practice exam runs anywhere Streamlit
runs, with no SciPy/NumPy install required.
"""

from __future__ import annotations

import math
from statistics import NormalDist

_ND = NormalDist()

# --------------------------------------------------------------------------
# Normal distribution
# --------------------------------------------------------------------------


def z_cdf(z: float) -> float:
    """P(Z <= z) for the standard normal distribution."""
    return _ND.cdf(z)


def z_critical(confidence: float) -> float:
    """Two-sided critical z value for a confidence level given as 0.95 etc."""
    return _ND.inv_cdf(1.0 - (1.0 - confidence) / 2.0)


def z_alpha(alpha: float) -> float:
    """Right-tail critical z value: the z with area `alpha` to its right."""
    return _ND.inv_cdf(1.0 - alpha)


# --------------------------------------------------------------------------
# Regularized incomplete beta function (drives the t and F distributions)
# --------------------------------------------------------------------------


def _betacf(a: float, b: float, x: float) -> float:
    """Continued fraction expansion for the incomplete beta function."""
    tiny = 1.0e-30
    max_iter = 300
    eps = 3.0e-14

    qab = a + b
    qap = a + 1.0
    qam = a - 1.0
    c = 1.0
    d = 1.0 - qab * x / qap
    if abs(d) < tiny:
        d = tiny
    d = 1.0 / d
    h = d

    for m in range(1, max_iter + 1):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        if abs(d) < tiny:
            d = tiny
        c = 1.0 + aa / c
        if abs(c) < tiny:
            c = tiny
        d = 1.0 / d
        h *= d * c

        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        if abs(d) < tiny:
            d = tiny
        c = 1.0 + aa / c
        if abs(c) < tiny:
            c = tiny
        d = 1.0 / d
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < eps:
            break
    return h


def betainc(a: float, b: float, x: float) -> float:
    """Regularized incomplete beta function I_x(a, b)."""
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    ln_front = (
        math.lgamma(a + b)
        - math.lgamma(a)
        - math.lgamma(b)
        + a * math.log(x)
        + b * math.log(1.0 - x)
    )
    front = math.exp(ln_front)
    if x < (a + 1.0) / (a + b + 2.0):
        return front * _betacf(a, b, x) / a
    return 1.0 - front * _betacf(b, a, 1.0 - x) / b


# --------------------------------------------------------------------------
# Student's t distribution
# --------------------------------------------------------------------------


def t_cdf(t: float, df: int) -> float:
    """P(T <= t) for a t distribution with `df` degrees of freedom."""
    x = df / (df + t * t)
    tail = 0.5 * betainc(df / 2.0, 0.5, x)
    return tail if t <= 0 else 1.0 - tail


def t_sf(t: float, df: int) -> float:
    """Right-tail area P(T > t)."""
    return 1.0 - t_cdf(t, df)


def t_alpha(alpha: float, df: int) -> float:
    """Right-tail critical t value: the t with area `alpha` to its right."""
    lo, hi = 0.0, 200.0
    target = 1.0 - alpha
    for _ in range(200):
        mid = (lo + hi) / 2.0
        if t_cdf(mid, df) < target:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2.0


def t_critical(confidence: float, df: int) -> float:
    """Two-sided critical t value for a confidence level given as 0.95 etc."""
    return t_alpha((1.0 - confidence) / 2.0, df)


# --------------------------------------------------------------------------
# F distribution (One-Way ANOVA)
# --------------------------------------------------------------------------


def f_sf(f: float, df1: int, df2: int) -> float:
    """Right-tail area P(F > f) for an F distribution with df1, df2."""
    if f <= 0:
        return 1.0
    x = df2 / (df2 + df1 * f)
    return betainc(df2 / 2.0, df1 / 2.0, x)


# --------------------------------------------------------------------------
# Formatting helpers
# --------------------------------------------------------------------------


def fmt(value: float, places: int = 2) -> str:
    """Round to `places` decimals and drop a trailing '-0'."""
    text = f"{value:.{places}f}"
    return "0" + text[2:] if text.startswith("-0.0") and float(text) == 0 else text


def interval(low: float, high: float, places: int = 3) -> str:
    return f"({fmt(low, places)}, {fmt(high, places)})"
