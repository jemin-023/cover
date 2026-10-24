"""Paired-seed statistics for the harness JSON files (numpy + math only).

paired(R, world, a, b, key): per-seed differences a - b (seed index order); sign-adjusted wins via harness.SIGN.
t_one_sided(x): one-sided p-value of a paired t-test for mean < 0 (Student t via the regularised incomplete beta).
sign_p(k, n): one-sided sign-test p-value P(Bin(n, 1/2) >= k).
"""
import json
import math
import numpy as np

SIGN = dict(mean=1, worst=1, mixt=1, xent=-1, jitter=-1, c4=1, c4x=-1, odrop=-1)


def load(path):
    d = json.load(open(path))
    return {(r["world"], r["arm"], r["seed"]): r for r in d["runs"]}, d["best"]


def paired(R, world, a, b, key, seeds):
    out = []
    for s in seeds:
        ra, rb = R.get((world, a, s)), R.get((world, b, s))
        if ra and rb and ra.get(key) is not None and rb.get(key) is not None:
            out.append(ra[key] - rb[key])
    return np.array(out, dtype=float)


def wins(d, key):
    return int(np.sum(SIGN[key] * d > 0))


def _betacf(a, b, x):
    qab, qap, qam = a + b, a + 1, a - 1
    c, d = 1.0, 1 - qab * x / qap
    d = 1 / d if abs(d) > 1e-300 else 1e300
    h = d
    for m in range(1, 300):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1 + aa * d
        d = 1 / d if abs(d) > 1e-300 else 1e300
        c = 1 + aa / c if abs(c) > 1e-300 else 1e300
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1 + aa * d
        d = 1 / d if abs(d) > 1e-300 else 1e300
        c = 1 + aa / c if abs(c) > 1e-300 else 1e300
        de = d * c
        h *= de
        if abs(de - 1) < 1e-14:
            break
    return h


def betai(a, b, x):
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    bt = math.exp(math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log(1 - x))
    return bt * _betacf(a, b, x) / a if x < (a + 1) / (a + b + 2) else 1 - bt * _betacf(b, a, 1 - x) / b


def t_one_sided(x):
    """p-value for H1: mean(x) < 0."""
    n = len(x)
    t = x.mean() / (x.std(ddof=1) / math.sqrt(n))
    df = n - 1
    p_two_tail_abs = betai(df / 2, 0.5, df / (df + t * t))     # P(|T| > |t|)
    return p_two_tail_abs / 2 if t < 0 else 1 - p_two_tail_abs / 2


def sign_p(k, n):
    return sum(math.comb(n, j) for j in range(k, n + 1)) / 2 ** n


def line(d, key):
    return f"{d.mean():+.4f} ± {d.std(ddof=1):.4f} ({wins(d, key)}/{len(d)})"
