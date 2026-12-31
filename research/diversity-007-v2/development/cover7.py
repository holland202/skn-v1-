"""How often do the intervals of score7.py miss, in studies drawn from the development maps? Usage: python3 cover7.py DEVELOPMENT.csv ...      run from the folder of score7.py; needs numpy"""
import os, math, sys
sys.path.insert(0, os.getcwd())
import numpy as np, score7
f = {}
for r in score7.read(sys.argv[1:]): f.setdefault((r['borders'], r['condition'], r['arm']), {})[int(r['seed'])] = int(r['finds'])
rng = np.random.default_rng(20261230); n = 8192; reps = 40000; worst = []; any_miss = 0
for name, _, a, b, kind, bound in score7.CONTRASTS:
    d = np.array([f[a][s] - f[b][s] for s in sorted(f[a])], float); v, c = np.unique(d, return_counts=True)
    k = rng.multinomial(n, c / c.sum(), size=reps); m = k @ v / n; sd = np.sqrt((k @ v**2 - n * m**2) / (n - 1)); miss = np.mean(np.abs(m - d.mean()) > score7.Z * sd / math.sqrt(n)); worst.append((miss, name, d.std(ddof=1)))
z = score7.Z; one = math.erfc(z / math.sqrt(2)); k = len(score7.CONTRASTS)
print('%d comparisons; normal theory: one interval misses %.4f%%, at most %.2f%% that any does' % (k, 100 * one, 100 * k * one))
print('resampled studies of %d maps, %d each: misses from %.3f%% to %.3f%%, sum over all comparisons %.2f%%; spread %.1f to %.1f finds' % (n, reps, 100 * min(worst)[0], 100 * max(worst)[0], 100 * sum(w[0] for w in worst), min(w[2] for w in worst), max(w[2] for w in worst)))
