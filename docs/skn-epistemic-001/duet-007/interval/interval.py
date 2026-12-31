"""Is 400 worlds a cure? Gemini's objection of 2026-12-31, section 2, in numbers. And an interval that needs no assumption about the shape.

    python interval.py LEDGER ENGINE_FOLDER
Reads the finished development results (seeds 0 to 19, exploratory). It runs no world and draws no study seed. Resampling uses NumPy with text labels.
"""
import json, math, sys
from multiprocessing import Pool
import numpy as np
from scipy import stats
sys.path.insert(0, sys.argv[2])
import skn_score as sc
SIDE = 0.01 / 12                                          # promised miss per side
rows = {}
for line in open(sys.argv[1]):
    q = json.loads(line.split(" ", 1)[1]); rows.setdefault(q["seed"], {})[q["arm"]] = q["f_bar"]
D = {p: np.array(sc.contrast(rows, w)) for p, (w, _, _) in sc.PREDICTIONS.items()}
RANGE = {p: sum(abs(v) for v in w.values()) for p, (w, _, _) in sc.PREDICTIONS.items()}       # a difference of means in [0, 1] lies in [-1, 1], the interaction in [-2, 2]
rng_of = lambda *label: np.random.default_rng(list(("skn-epistemic-001 interval " + " ".join(map(str, label))).encode()))


def student(job):
    """Times nominal: interval wholly above the truth, wholly below. The truth is the mean of what is drawn from."""
    name, values, weights, n, runs = job
    r, v = rng_of("t", name, n), np.asarray(values); truth = float(np.dot(v, weights)); crit = stats.t.ppf(1 - SIDE, n - 1); hi = lo = 0
    block = max(1, 2_000_000 // n)
    for _ in range(runs // block):
        d = v[r.choice(len(v), (block, n), p=weights)] if len(set(weights)) > 1 else v[r.integers(0, len(v), (block, n))]
        m = d.mean(1); h = crit * d.std(1, ddof=1) / math.sqrt(n); hi += int((m - h > truth).sum()); lo += int((m + h < truth).sum())
    k = runs // block * block
    return name, n, hi / k / SIDE, lo / k / SIDE


def boot_t(job):
    """Gemini's other proposal: a Studentized bootstrap with 10,000 draws, n = 100."""
    name, values, weights, n, runs, part = job
    r, v = rng_of("boot", name, n, part), np.asarray(values); truth = float(np.dot(v, weights)); hi = lo = 0
    for _ in range(runs):
        d = v[r.choice(len(v), n, p=weights)]; m, s = d.mean(), d.std(ddof=1)
        b = d[r.integers(0, n, (10_000, n))]; bs = b.std(1, ddof=1); ok = bs > 0
        q = np.quantile((b.mean(1)[ok] - m) / bs[ok], [SIDE, 1 - SIDE]) * s
        hi += m - q[1] > truth; lo += m - q[0] < truth
    return name, n, runs, hi, lo


def betting(x, alpha, c=0.75):
    """Hedged betting interval for the mean of values in [0, 1] (Waudby-Smith and Ramdas, predictable plug-in). Holds for every distribution in that range, at every n."""
    n = len(x); t = np.arange(1, n + 1)
    mean = (0.5 + np.cumsum(x)) / (t + 1); var = (0.25 + np.cumsum((x - mean) ** 2)) / (t + 1)
    lam = np.sqrt(2 * math.log(2 / alpha) / (n * np.concatenate([[0.25], var[:-1]])))
    goal = math.log(2 / alpha)
    up = lambda m: np.max(np.cumsum(np.log1p(np.minimum(lam, c / m) * (x - m)))) >= goal            # the mean is above m
    down = lambda m: np.max(np.cumsum(np.log1p(-np.minimum(lam, c / (1 - m)) * (x - m)))) >= goal   # the mean is below m
    lo, a, b = 0.0, 1e-9, float(np.clip(x.mean(), 1e-6, 1 - 1e-6))
    if up(a):
        for _ in range(45): mid = (a + b) / 2; a, b = (mid, b) if up(mid) else (a, mid)
        lo = a
    hi, a, b = 1.0, float(np.clip(x.mean(), 1e-6, 1 - 1e-6)), 1 - 1e-9
    if down(b):
        for _ in range(45): mid = (a + b) / 2; a, b = (a, mid) if down(mid) else (mid, b)
        hi = b
    return lo, hi


def width(job):
    p, n, k = job
    r = rng_of("bet", p, n, k); d = D[p][r.integers(0, 20, n)]; R = RANGE[p] / 2; lo, hi = betting((d + R) / (2 * R), 0.01 / 6)
    truth = float(D[p].mean()); lo, hi = lo * 2 * R - R, hi * 2 * R - R
    return p, n, (hi - lo) / 2, not lo <= truth <= hi


RARE = np.concatenate([D["P4"], D["P4"] - 0.05]), np.array([0.98 / 20] * 20 + [0.02 / 20] * 20)    # 1 world in 50 is 0.05 lower: Gemini's "1-in-50 catastrophic world", made up

if __name__ == "__main__":
    flat = np.full(20, 1 / 20)
    with Pool() as pool:
        a = pool.map_async(student, [(p, D[p], flat, n, 1_200_000 if n < 1000 else 400_000) for n in (100, 400, 2000) for p in D] + [("rare", *RARE, n, 400_000) for n in (100, 200, 400, 2000)], chunksize=1)
        b = pool.map_async(boot_t, [("P4", D["P4"], flat, 100, 500, k) for k in range(8)] + [("rare", *RARE, 100, 250, k) for k in range(8)], chunksize=1)
        c = pool.map_async(width, [(p, n, k) for p in ("P1", "P4", "P6") for n in (400, 1000, 1500, 2000, 3000) for k in range(40)], chunksize=10)
        A, B, C = a.get(), b.get(), c.get()
    print(f"a 1-in-50 world is missing from 20 worlds with chance {0.98 ** 20:.3f}, from 100 with {0.98 ** 100:.3f}, from 400 with {0.98 ** 400:.5f}")
    print("\nStudent t, resampled from the 20 finished worlds. Times the promised miss rate, worse side:")
    for p in D: print(f"  {p}: " + ", ".join(f"n = {n}: {max(h, l):.2f}" for q, n, h, l in A if q == p))
    print("  with a made-up 1-in-50 world 0.05 lower (P4): " + ", ".join(f"n = {n}: {max(h, l):.1f}" for q, n, h, l in A if q == "rare"))
    print("\nStudentized bootstrap, 10,000 draws, n = 100:")
    for name in ("P4", "rare"):
        k = [q for q in B if q[0] == name]; runs, hi, lo = (sum(q[i] for q in k) for i in (2, 3, 4))
        print(f"  {name}: {runs} panels, too high {hi}, too low {lo}. Promised: {runs * SIDE:.1f} on each side")
    print("\nBetting interval without any assumption about the shape, level 1 - 0.01/6. Half-width, mean of 40 panels, and panels that miss the truth:")
    for p in ("P1", "P4", "P6"):
        print(f"  {p}: " + ", ".join(f"n = {n}: {np.mean([w for q, m, w, _ in C if (q, m) == (p, n)]):.4f} ({sum(z for q, m, _, z in C if (q, m) == (p, n))})" for n in (400, 1000, 1500, 2000, 3000)))
