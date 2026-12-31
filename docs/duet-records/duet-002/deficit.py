"""Rival to the recovery score, same coin flips: D = VETERAN's new cells minus the arm's, summed over 80 ticks. 100 imaginary studies of 512 maps."""
import random; from statistics import mean, stdev
from multiprocessing import Pool
from recovery import counts, score
def study(a):
    p, k, i = a; rng = random.Random(f'{p}/{k}/{i}'); S = []; D = []
    for _ in range(512):
        v, near, none = (counts(rng, lambda t, q=q: q) for q in (p, p, k * p)); V = sum(v)
        if V: S.append(score(near, V) - .5 * score(none, V))
        D.append((V - sum(near)) - .5 * (V - sum(none)))
    up = lambda x: mean(x) + 1.96 * stdev(x) / len(x) ** .5; lo = lambda x: mean(x) - 1.96 * stdev(x) / len(x) ** .5
    return a[:2], up(S) < 0, lo(S) > 0, up(D) < 0, lo(D) > 0
if __name__ == '__main__':
    out = {}
    with Pool() as pool:
        for k, *r in pool.imap(study, [(p, k, i) for p in (0.05, .2, .4, .6) for k in (.8, .6) for i in range(100)], 4): out.setdefault(k, []).append(r)
    print('NEAR as good as VETERAN, so the whole loss of NONE is repaired. Share of 100 studies whose 95% interval says ...')
    for k, r in out.items():
        a, b, c, d = (round(100 * mean(x)) for x in zip(*r)); print(k, f'score: P5 supported {a}, refuted {b} | deficit: supported {c}, refuted {d}')
