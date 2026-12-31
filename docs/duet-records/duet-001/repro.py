# Run in examples/eight-searchers at 6384fa4. World seeds are not integers, so no study range holds them. No targets are read.
from statistics import mean, median
import handover as H
src = open('search.py').read()
hook = "        if t == 80:\n"
assert src.count(hook) == 1
G = {'__name__': 'x', 'SNAP': []}
exec(src.replace(hook, hook + "            SNAP.append((masks[:], [set(k) for k in know], [set(b) for b in blocked], [set(g) for g in gap], pos[:], set(first)))\n"), G)
seeds = [i + .5 for i in range(8)] + [10000.5 + i for i in range(4)]
for s in seeds: G['run'](s, 'T', False)
S, D = G['SNAP'], H.distance
far = lambda p, q: sum(D(p, f % 1600) <= 5 for f in q)
def bits(m):
    while m: b = m & -m; m -= b; yield b.bit_length() - 1
print('decoding differs from search.py:', sum(H.unpack(m[i], i) != (k[i], b[i], g[i]) for m, k, b, g, p, f in S for i in range(8)), 'of', 8 * len(S))
only, short, near, miss, turn = [], [], [], [], []
for m, k, b, g, p, f in S:
    full = H.handover(m, 0, p[0], 'FULL')
    for w in (0, 1):
        only.append((m[w] & ~full).bit_count()); short.append((full & ~m[w]).bit_count())
        q = list(bits(H.handover(m, w, p[w], 'NEAR', 100))); near.append(far(p[w], q))
        for o in range(1, 1600):
            x, y = divmod(o, 40)
            miss.append(far(p[w], [(c % 40 + x) % 40 + 40 * ((c % 1600 // 40 + y) % 40) for c in q]))
        x0, y0 = p[w] % 40, p[w] // 40   # quarter turn round the newcomer
        turn.append(far(p[w], [(x0 - (c % 1600 // 40 - y0)) % 40 + 40 * ((y0 + c % 40 - x0) % 40) for c in q]))
print('facts only a replaced walker holds:', max(only), '| FULL minus VETERAN:', min(short), 'to', max(short))
print('facts within 5 steps: NEAR', round(mean(near), 1), '| MISPLACED mean', round(mean(miss), 1), 'median', median(miss), '| quarter turn', round(mean(turn), 1))
print('same seed, both newcomers, same RANDOM packet:', sum(H.handover(m, 0, p[0], 'RANDOM', 100, 9) == H.handover(m, 1, p[1], 'RANDOM', 100, 9) for m, _, _, _, p, _ in S), 'of', len(S))
print('MISPLACED breaks know <= first:', sum(not H.unpack(H.handover(m, 0, p[0], 'MISPLACED', 100, 1), 0)[0] <= f for m, _, _, _, p, f in S), 'of', len(S))
