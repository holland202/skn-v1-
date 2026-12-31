import random
from statistics import mean
def counts(rng, p): return [sum(rng.random() < p for _ in (0, 1)) for _ in range(80)]
def score(c, V): return next((t for t in range(10, 81) if 8 * sum(c[t - 10:t]) >= V), 81)
for p in (0.2, 0.4):
    s = {}
    for k in (1, 0.8, 0.6):
        rng = random.Random(f'{p}/{k}')
        s[k] = [score(counts(rng, k * p), V) for V in (sum(counts(rng, p)) for _ in range(20000)) if V]
        print(f'VETERAN {p}, arm at {k}: mean {mean(s[k]):.1f}, recovered {100 * mean(x < 81 for x in s[k]):.1f}%')
    print('  P5 with NEAR = VETERAN and NONE at 0.8:', round(mean(s[1]) - 0.5 * mean(s[0.8]), 1), '(must be 0 or less)')
