"""Does the paired t interval keep its promise for differences shaped like the 20 development worlds? Gemini's four checks, and a check of its rule of thumb.

    python tails.py LEDGER ENGINE_FOLDER [LEDGER2]
Reads finished development results (seeds 0 to 19). It runs no world and draws no study seed. Resampling uses NumPy with a text label.
"""
import json, math, sys
import numpy as np
from scipy import stats
sys.path.insert(0, sys.argv[2])
import skn_score as sc
rng = np.random.default_rng(list(b"skn-epistemic-001 tails"))
rows, shifts = {}, {}
for line in open(sys.argv[1]):
    q = json.loads(line.split(" ", 1)[1]); rows.setdefault(q["seed"], {})[q["arm"]] = q["f_bar"]; shifts[q["seed"]] = q["shifts"]
    if q["arm"] == "A1": globals().setdefault("stuck", {})[q["seed"]] = q["inflated_share"]
SIDE = 0.01 / 12
CRIT = stats.t.ppf(1 - SIDE, 99)
print(f"{len(rows)} worlds, critical value {CRIT!r}, scorer {sc.t_quantile(1 - SIDE, 99)!r}, nominal miss per side 1 in {1 / SIDE:.0f}")


def misses(draw, truth, runs=1_000_000, n=100, block=20_000):
    """Share of panels whose interval lies wholly above or wholly below the true mean."""
    hi = lo = 0
    for _ in range(runs // block):
        d = draw((block, n)); m = d.mean(1); half = CRIT * d.std(1, ddof=1) / math.sqrt(n)
        hi += int((m - half > truth).sum()); lo += int((m + half < truth).sum())
    return hi / runs, lo / runs


def shape(d):
    boot = d[rng.integers(0, len(d), (20_000, len(d)))]
    return stats.skew(d, bias=False), stats.kurtosis(d, bias=False), stats.shapiro(d).pvalue, np.corrcoef(boot.mean(1), boot.std(1, ddof=1))[0, 1], boot.mean(1)


print("\ncontrast | mean | sd | skewness | excess kurtosis | Shapiro p | corr(mean, sd) | BCa upper/lower width | acceleration | interval too high | too low (times nominal)")
for pid, (w, _, _) in sc.PREDICTIONS.items():
    d = np.array(sc.contrast(rows, w)); sk, ku, p, c, means = shape(d)
    b = sc.bca(list(d), list(means), level_alpha=0.05)
    ratio = (b["high"] - d.mean()) / (d.mean() - b["low"])
    hi, lo = misses(lambda s: d[rng.integers(0, len(d), s)], math.fsum(d) / len(d))
    name = " ".join(f"{'+' if v > 0 else '-'}{a}" for a, v in w.items())
    print(f"{pid} {name} | {d.mean():+.4f} | {d.std(ddof=1):.4f} | {sk:+.2f} | {ku:+.2f} | {p:.3f} | {c:+.2f} | {ratio:.2f} | {b['acceleration']:+.3f} | {hi / SIDE:.2f} | {lo / SIDE:.2f}")
    print(f"      against the number of shifts r = {np.corrcoef(d, [shifts[s] for s in sorted(rows)])[0, 1]:+.2f}, against A1's share of false high claims r = {np.corrcoef(d, [stuck[s] for s in sorted(rows)])[0, 1]:+.2f}, "
          f"largest world {np.abs(d - d.mean()).max() / d.std(ddof=1):.1f} sd out")

print("\nHow far can 20 worlds tell? The same numbers for normal data, 20 values, 95% range:")
z = rng.standard_normal((20_000, 20)); s = stats.skew(z, axis=1, bias=False); print(f"  skewness {np.quantile(s, 0.025):+.2f} to {np.quantile(s, 0.975):+.2f}")
cs = [np.corrcoef(b.mean(1), b.std(1, ddof=1))[0, 1] for q in z[:400] for b in [q[rng.integers(0, 20, (1000, 20))]]]
print(f"  corr(mean, sd) {np.quantile(cs, 0.025):+.2f} to {np.quantile(cs, 0.975):+.2f}, above 0.35 in {np.mean(np.abs(cs) > 0.35):.0%} of normal samples")

print("\nGemini's rule of thumb, n = 100, shifted gamma data with a known skewness. Times nominal, bad side | good side:")
for g1 in (0.0, 0.5, 1.0, 2.0, 3.0):
    if g1: k = 4 / g1 ** 2; hi, lo = misses(lambda s: rng.gamma(k, 1.0, s), k)
    else: hi, lo = misses(lambda s: rng.standard_normal(s), 0.0)
    edge = g1 / (6 * math.sqrt(100)) * (2 * CRIT ** 2 + 1) * stats.norm.pdf(CRIT) / SIDE
    print(f"  skewness {g1:.1f}: {max(hi, lo) / SIDE:.2f} | {min(hi, lo) / SIDE:.2f}   (first-order formula adds {edge:.2f})")
