"""Coverage of the proposed bootstrap at the threshold. Populations: published paired differences, SWARM-KNOWLEDGE-001."""
import csv, sys
import numpy as np
from collections import defaultdict
d = defaultdict(dict)
for r in csv.DictReader(open(sys.argv[1])): d[r['layout'], r['loss'], r['mode']][r['seed']] = int(r['targets'])
g = np.random.default_rng(int(sys.argv[4])); B, N, p = 4000, 3000, .003125
x, y, loss = sys.argv[2], sys.argv[3], '0'
pops = [np.array([d[l, loss, x][s] - d[l, loss, y][s] for s in d[l, loss, x]]) for l in ('uniform', 'clusters')]
truth = np.mean([q.mean() for q in pops]); hi = lo = 0; w = []
for _ in range(N):
    tot = np.zeros(B)
    for q in pops:
        v, c = np.unique(g.choice(q, 256), return_counts=True)
        tot += g.multinomial(256, c / 256, size=B) @ v / 512
    a, b = np.partition(tot, (int(np.ceil(B * p)) - 1, int(np.ceil(B * (1 - p))) - 1))[[int(np.ceil(B * p)) - 1, int(np.ceil(B * (1 - p))) - 1]]
    lo += a > truth; hi += b < truth; w.append((b - a) / 2)
print(f'{x}-{y}: lower limit above truth {100 * lo / N:.2f}%, upper below {100 * hi / N:.2f}% (nominal 0.31 each); half width {np.mean(w):.2f} targets')
