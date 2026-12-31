"""The proposed recovery score on coin flips only: two walkers, 80 ticks, each finds a new cell with a fixed chance. No simulator, no maps."""
import random; from statistics import mean, median
from multiprocessing import Pool
def counts(rng, rate): return [sum(rng.random() < rate(t) for _ in (0, 1)) for t in range(80)]
def score(c, V):
    s = sum(c[:10])
    for t in range(10, 81):
        if 8 * s >= V: return t
        if t < 80: s += c[t] - c[t - 10]
    return 81
def job(a):
    p, k, n = a; rng = random.Random(f'{p}/{k}'); r = []; zero = 0
    while len(r) < n:
        V = sum(counts(rng, lambda t: p))
        if not V: zero += 1; continue
        r.append((score(counts(rng, lambda t: k * p), V), sum(counts(rng, lambda t: k * p)) - V))
    s = [x for x, _ in r]
    return p, k, mean(s), median(s), mean(x == 10 for x in s), mean(x <= 80 for x in s), zero
if __name__ == '__main__':
    # check the score itself
    assert score([1] * 80, 80) == 10 and score([0] * 80, 1) == 81 and score([0] * 70 + [1] * 10, 80) == 80 and score([0] * 79 + [1], 8) == 80
    P = (0.05, 0.2, 0.4, 0.6); K = (1.0, 0.8, 0.6, 0.4, 0.2); out = {}
    with Pool() as pool:
        for r in pool.imap(job, [(p, k, 20000) for p in P for k in K]): out[r[:2]] = r[2:]
    print('VETERAN rate | arm rate as share of it | mean score | median | at move 10 already | ever recovered')
    for (p, k), (m, md, at, ever, z) in out.items(): print(f'{p:4} {k:4} {m:6.1f} {md:6} {100*at:6.1f}% {100*ever:6.1f}%')
    print('P5 (NEAR minus half of NONE, at most 0), if NEAR is exactly as good as VETERAN:')
    for p in P: print(' ', p, {f'NONE at {k}': round(out[p, 1.0][0] - .5 * out[p, k][0], 1) for k in K})
