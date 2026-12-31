"""ROTATED against my own complex-number rotation, on the twelve synthetic snapshots of duet/001. No step after 80, no targets read."""
import sys; from collections import Counter; from statistics import mean
from unittest.mock import patch
EX = sys.argv[1]; sys.path.insert(0, EX); import handover as H
src = open(EX + '/search.py').read(); hook = "        if t == 80:\n"; assert src.count(hook) == 1
G = {'__name__': 'x', 'SNAP': []}
exec(src.replace(hook, hook + "            SNAP.append((masks[:], pos[:], req[:], set(first)))\n"), G)
for s in [i + .5 for i in range(8)] + [10000.5 + i for i in range(4)]: G['run'](s, 'T', False)
def facts(m):
    r = set()
    while m: b = m & -m; m -= b; r.add(divmod(b.bit_length() - 1, 1600))
    return r
class Fix:
    def __init__(s, v): s.v = v
    def randrange(s, a, b): return s.v
wrong = n = 0; keep = {1: [], 2: [], 3: []}; tv = {1: [], 2: [], 3: []}; tb = {1: [], 2: [], 3: []}; own = []; bybud = {}
for m, pos, req, first in G['SNAP']:
    team = facts(H.handover(m, 0, pos[0], 'FULL', seed=1))
    for w in (0, 1):
        p = pos[w]; c0 = complex(p % 40, p // 40)
        for budget in (25, 50, 100, 200, 400):
            near = facts(H.handover(m, w, p, 'NEAR', budget, seed=1))
            for t in (1, 2, 3):
                want = set()
                for k, c in near:
                    z = c0 + (complex(c % 40, c // 40) - c0) * 1j ** t
                    want.add((k, round(z.real) % 40 + 40 * (round(z.imag) % 40)))
                with patch('handover.Random', return_value=Fix(t)): got = facts(H.handover(m, w, p, 'ROTATED', budget, seed=1))
                sh = lambda q: Counter((k, H.distance(p, c)) for k, c in q)
                n += 1; wrong += got != want or sh(got) != sh(near)
                bybud.setdefault(budget, []).append(len(got & team) / len(got))
                if budget == 100:
                    keep[t].append(len(got & near))
                    v = [c for k, c in got if k == 0]; b = [(k, c) for k, c in got if k]
                    tv[t].append(mean(c in first for c in v)); tb[t].append(mean(req[c] == (1 if k == 1 else 0) for k, c in b))
                    own.append((0, p) in got and (0, p) in near)
print('ROTATED cases', n, 'wrong', wrong)
for t in (1, 2, 3): print(90 * t, 'degrees, b=100: same as NEAR', round(mean(keep[t]), 1), 'of 100 (max', str(max(keep[t])) + ') | visited marks true', round(100 * mean(tv[t]), 1), '% | block marks true', round(100 * mean(tb[t]), 1), '%')
print("newcomer's own cell stays right in", sum(own), 'of', len(own))
print('share of ROTATED facts the team holds, by budget', {b: round(100 * mean(v), 1) for b, v in bybud.items()})
turns = Counter(); two = 0
import random
for s in range(30000): turns[random.Random(s).randrange(1, 4)] += 1
print('turns over 30000 seeds', dict(sorted(turns.items())))
m, pos = G['SNAP'][0][:2]
print('seed=None accepted; different RANDOM packets in 20 calls:', len({H.handover(m, 0, pos[0], 'RANDOM', 100, seed=None) for _ in range(20)}))
print('seed 5 and seed -5 give the same packet:', H.handover(m, 0, pos[0], 'RANDOM', 100, seed=5) == H.handover(m, 0, pos[0], 'RANDOM', 100, seed=-5))
