"""SKN-EPISTEMIC-001 Revision 1: scorer. Paired Student t intervals, Bonferroni over six contrasts. Standard library only.

Confirmation is on hold. `score` needs exactly n complete paired worlds and refuses anything else instead of guessing.
"""
from __future__ import annotations

import math
from statistics import NormalDist

K_FAM, ALPHA, N_CONF, DELTA = 6, 0.01, 100, 0.010
# id: (weights per arm, threshold, direction). direction "above": claim is mean > threshold.
PREDICTIONS = {
    "P1": ({"A3": 1, "A1": -1}, DELTA, "above"),
    "P2": ({"A3": 1, "A2": -1}, DELTA, "above"),
    "P3": ({"A3": 1, "A5": -1}, DELTA, "below"),
    "P4": ({"A4": 1, "A3": -1}, DELTA, "below"),
    "P5": ({"A3": 1, "A0": -1}, DELTA, "above"),
    "P6": ({"A4": 1, "A3": -1, "A2": -1, "A1": 1}, -DELTA, "below"),
}
ARMS = ("A0", "A1", "A2", "A3", "A4", "A5")


def _betacf(a, b, x):
    c, d = 1.0, 1.0 - (a + b) * x / (a + 1.0)
    d = 1.0 / (d or 1e-300)
    h = d
    for m in range(1, 400):
        for num in (m * (b - m) * x / ((a + 2 * m - 1) * (a + 2 * m)), -(a + m) * (a + b + m) * x / ((a + 2 * m) * (a + 2 * m + 1))):
            d = 1.0 / ((1.0 + num * d) or 1e-300)
            c = (1.0 + num / c) or 1e-300
            h *= d * c
        if abs(d * c - 1.0) < 1e-16:
            break
    return h


def t_sf(t, df):
    """Upper tail of Student t for t >= 0."""
    x = df / (df + t * t)
    a, b = df / 2.0, 0.5
    front = math.exp(math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log1p(-x))
    ib = front * _betacf(a, b, x) / a if x < (a + 1) / (a + b + 2) else 1.0 - front * _betacf(b, a, 1 - x) / b
    return 0.5 * ib


def t_quantile(p, df):
    lo, hi = 0.0, 1e3
    for _ in range(200):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if t_sf(mid, df) > 1.0 - p else (lo, mid)
    return (lo + hi) / 2


def interval(d, k_fam=K_FAM, alpha=ALPHA):
    n = len(d)
    if n < 2 or not all(math.isfinite(v) for v in d):
        raise ValueError("UNSCORABLE_INPUT")
    if len(set(d)) == 1:
        raise ValueError("INVALID_ZERO_VARIANCE")
    mean = math.fsum(d) / n
    sd = math.sqrt(math.fsum((v - mean) ** 2 for v in d) / (n - 1))
    half = t_quantile(1 - alpha / k_fam / 2, n - 1) * sd / math.sqrt(n)
    return dict(n=n, mean=mean, sd=sd, half=half, low=mean - half, high=mean + half)


def verdict(low, high, threshold, direction):
    if direction == "above":
        return "SUPPORTED" if low > threshold else "REFUTED" if high < threshold else "INSUFFICIENT_EVIDENCE"
    return "SUPPORTED" if high < threshold else "REFUTED" if low > threshold else "INSUFFICIENT_EVIDENCE"


def contrast(rows, weights):
    """rows: {seed: {arm: F-bar}}. Pairing is by seed key, never by position."""
    return [math.fsum(w * rows[s][a] for a, w in weights.items()) for s in sorted(rows)]


def table(records, n=N_CONF):
    """records: iterable of (seed, arm, value). Refuses missing, repeated, unknown or non-finite entries."""
    rows = {}
    for seed, arm, value in records:
        if arm not in ARMS or not isinstance(value, float) or not math.isfinite(value):
            raise ValueError("RECORD_INVALID")
        if arm in rows.setdefault(seed, {}):
            raise ValueError("RECORD_DUPLICATE")
        rows[seed][arm] = value
    if len(rows) != n or any(set(r) != set(ARMS) for r in rows.values()):
        raise ValueError("PANEL_INCOMPLETE")
    return rows


def score(records, n=N_CONF):
    rows, out = table(records, n), {}
    for pid, (weights, threshold, direction) in PREDICTIONS.items():
        ci = interval(contrast(rows, weights))
        out[pid] = dict(ci, threshold=threshold, direction=direction, verdict=verdict(ci["low"], ci["high"], threshold, direction))
    return out


def bca(d, resample_means, level_alpha=ALPHA / K_FAM):
    """Sensitivity interval only. resample_means are supplied by the caller, so the scorer draws no random numbers."""
    nd, n, mean = NormalDist(), len(d), math.fsum(d) / len(d)
    b = sorted(resample_means)
    below = (sum(v < mean for v in b) + 0.5 * sum(v == mean for v in b)) / len(b)
    z0 = nd.inv_cdf(below)
    jack = [(n * mean - v) / (n - 1) for v in d]
    centre = math.fsum(jack) / n
    num, den = math.fsum((centre - j) ** 3 for j in jack), math.fsum((centre - j) ** 2 for j in jack)
    acc = num / (6 * den ** 1.5) if den else 0.0

    def cut(q):
        z = nd.inv_cdf(q)
        p = nd.cdf(z0 + (z0 + z) / (1 - acc * (z0 + z)))
        return b[min(max(math.ceil(p * len(b)) - 1, 0), len(b) - 1)]
    return dict(low=cut(level_alpha / 2), high=cut(1 - level_alpha / 2), acceleration=acc, bias=z0)
