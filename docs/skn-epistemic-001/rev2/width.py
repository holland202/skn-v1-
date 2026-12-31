"""How wide is the interval, and how often does it miss? Made-up differences only."""
import sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from interval2 import interval

def one(job):
    sd, n, cap, kind, k = job; r = np.random.default_rng([7, int(sd * 1e4), n, int(cap * 100), k]); mean = 0.004
    d = r.normal(mean, sd, n) if kind == "normal" else mean + sd * (r.exponential(1, n) - 1) if kind == "skewed" else mean + np.where(r.random(n) < 0.001, -1 + 0.001, 0.001)
    lo, hi = interval(np.clip(d, -1, 1), worlds=n, alpha=0.01 / 14 if kind != "rare" else 0.05, cap=cap); return (hi - lo) / 2, not lo <= mean <= hi

if __name__ == "__main__":
    jobs = [(sd, n, cap, "normal", k) for sd in (0.01, 0.02, 0.03, 0.05) for n in (2000, 4000) for cap in (0.75, 0.9) for k in range(8)]
    jobs += [(0.05, 1000, 0.9, kind, k) for kind in ("skewed", "rare") for k in range(1000)]
    with ProcessPoolExecutor(4) as p: out = list(p.map(one, jobs, chunksize=8))
    seen = {}
    for j, o in zip(jobs, out): seen.setdefault(j[:4], []).append(o)
    for k, v in seen.items(): print(f"SD {k[0]:.2f} worlds {k[1]} cap {k[2]:.2f} {k[3]:7} half-width {np.mean([a for a, _ in v]):.4f}" + (f" | misses {sum(b for _, b in v)} of {len(v)}" if len(v) > 50 else ""))
