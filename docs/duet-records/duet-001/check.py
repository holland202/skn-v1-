"""duet/001: independent check of skn-v1- PR #24 at 6384fa4. Scratch only. Non-integer world seeds; prints no arm outcome."""
import copy, importlib.util, random, sys
from collections import Counter, deque
from statistics import mean, median
EX = sys.argv[1]
sys.dont_write_bytecode = True
def load(name, path, patch=None):
    src = open(path).read()
    if patch:
        assert src.count(patch[0]) == 1, patch
        src = src.replace(*patch)
    m = importlib.util.module_from_spec(importlib.util.spec_from_loader(name, loader=None))
    exec(compile(src, path, 'exec'), m.__dict__)
    return m
H = load('handover', EX + '/handover.py')
S = load('search', EX + '/search.py')
SNAP = []
P = load('search_p', EX + '/search.py', ("        if t == 80:\n", "        if t == 80:\n            SNAP.append(__import__('copy').deepcopy((masks, know, blocked, gap, pos, req, set(first))))\n"))
P.SNAP = SNAP

# --- my own versions, written from the proposal and REVIEW.md, not from handover.py ---
def bfs(a):
    d, q = {a: 0}, deque([a])
    while q:
        v = q.popleft()
        for w in S.nbr[v]:
            if w not in d: d[w] = d[v] + 1; q.append(w)
    return d
BFS0 = {a: bfs(a) for a in (0, 39, 1560, 1599, 820)}
def facts(m): return {(b // 1600, b % 1600) for b in range(4800) if m >> b & 1}
def bits(fs): return sum(1 << k * 1600 + c for k, c in fs)

snaps = []
for s in [0.5, 1.5, 2.5, 3.5, 4.5, 5.5, 6.5, 7.5, 10000.5, 10001.5, 10002.5, 10003.5]:
    a = S.run(s, 'T', False); b = P.run(s, 'T', False)
    assert a == b, 'the hook changed the simulator'
    snaps.append((s, SNAP.pop()))
print('snapshots', len(snaps), '(hooked copy returns the same rows and trace as search.py)')

# 1 distance
bad = sum(H.distance(a, z) != d for a, D in BFS0.items() for z, d in D.items())
print('1 distance vs BFS on search.nbr: mismatches', bad, 'of', 5 * 1600)

# 2 class decoding against search.py's own sets; mask of physically valid world
bad = phys = 0
for s, (m, k, b, g, pos, req, first) in snaps:
    for i in range(8):
        bad += H.unpack(m[i], i) != (k[i], b[i], g[i])
        for kind, c in facts(m[i]):
            phys += (kind == 1 and req[c] != 1) or (kind == 2 and req[c] != 0) or (kind == 0 and c not in first)
print('2 unpack vs search.py know/blocked/gap: mismatches', bad, 'of', 8 * len(snaps), '; physically false facts in snapshots', phys)

# 3 all arms against my own selection
rng = random.Random('duet'); n = Counter(); bad = Counter()
def nearest(pool, p, budget):
    D = {(k, c): H.distance(p, c) for k, c in pool}     # distance already checked against BFS
    return set(sorted(pool, key=lambda f: (D[f], f[0] * 1600 + f[1]))[:budget])
for s, (m, k, b, g, pos, req, first) in snaps:
    pool = set().union(*(facts(x) for x in m[2:]))
    for w in (0, 1):
        before = list(m)
        for budget in (0, 1, 25, 50, 100, 200, 400, 5000):
            seed = rng.randrange(10**9); p = pos[w]
            got = {a: H.handover(m, w, p, a, budget, seed) for a in ('NONE', 'FULL', 'VETERAN', 'NEAR', 'RANDOM', 'MISPLACED')}
            near = nearest(pool, p, budget)
            want = {'NONE': 0, 'FULL': bits(pool), 'VETERAN': m[w], 'NEAR': bits(near)}
            for a, v in want.items(): n[a] += 1; bad[a] += got[a] != v
            r = facts(got['RANDOM']); n['RANDOM'] += 1; bad['RANDOM'] += not (r <= pool and len(r) == min(budget, len(pool)))
            q = facts(got['MISPLACED']); n['MISPLACED'] += 1
            shifts = [(x, y) for x in range(40) for y in range(40) if {(k0, (c % 40 + x) % 40 + 40 * ((c // 40 + y) % 40)) for k0, c in near} == q] if budget in (1, 25, 100) else None
            if shifts is not None: n['one nonzero offset'] += 1; bad['one nonzero offset'] += not (len(shifts) >= 1 and (0, 0) not in shifts)
            bad['MISPLACED'] += len(q) != len(near)
        bad['snapshot changed'] += before != list(m)
for a in n: print('3', a, 'cases', n[a], 'wrong', bad[a])
print('3 snapshot changed by the helper', bad['snapshot changed'])

# 4 donors on a lossless ring
out, miss, sizes = 0, [], []
for s, (m, k, b, g, pos, req, first) in snaps:
    pool = H.handover(m, 0, pos[0], 'FULL')
    for w in (0, 1):
        out += (m[w] & ~pool).bit_count(); miss.append((pool & ~m[w]).bit_count())
    sizes.append(pool.bit_count())
print('4 facts only the replaced walkers hold', out, '| FULL minus VETERAN per newcomer: min', min(miss), 'max', max(miss), '| facts in FULL: min', min(sizes), 'mean', round(mean(sizes), 1), 'max', max(sizes))
print('  worst FULL/VETERAN agreement over the union', round(100 * min(1 - x / y for x, y in zip(miss, [z for z in sizes for _ in (0, 1)])), 2), '%')
one = [(H.handover(m, 0, 0, 'FULL') & ~m[2]).bit_count() for _, (m, *_) in snaps]
print('  facts walker 2 alone lacks of the six-donor pool: max', max(one))

# 5 same seed, two newcomers
same = sum(H.handover(m, 0, pos[0], 'RANDOM', 100, 9) == H.handover(m, 1, pos[1], 'RANDOM', 100, 9) for _, (m, k, b, g, pos, *_) in snaps)
print('5 RANDOM(100), same seed: walkers 0 and 1 get the identical packet in', same, 'of', len(snaps))

# 6 ties at the cut: which kinds are dropped, and which rows
kept, cut = Counter(), Counter(); rows = {'kept': [], 'cut': []}
for s, (m, k, b, g, pos, *_ ) in snaps:
    pool = facts(H.handover(m, 0, 0, 'FULL'))
    for w in (0, 1):
        for budget in (25, 50, 100, 200, 400):
            near = facts(H.handover(m, w, pos[w], 'NEAR', budget))
            edge = max(H.distance(pos[w], c) for _, c in near)
            shell = [f for f in pool if H.distance(pos[w], f[1]) == edge]
            for f in shell:
                name = 'visited' if f[0] == 0 else 'own-class block' if f[0] == 1 + w % 2 else 'gap'
                (kept if f in near else cut)[w, name] += 1
for w in (0, 1): print('6 last shell, walker', w, {x: f'{kept[w, x]} kept / {cut[w, x]} cut' for x in ('visited', 'own-class block', 'gap')})

# 7 the shifted control, all 1599 offsets, NEAR(100)
true_v, true_b, local_n, local_m, nearestm = [], [], [], [], []
for s, (m, k, b, g, pos, req, first) in snaps:
    for w in (0, 1):
        near = facts(H.handover(m, w, pos[w], 'NEAR', 100)); p = pos[w]
        vis = [c for kk, c in near if kk == 0]; blk = [(kk, c) for kk, c in near if kk]
        local_n.append(sum(H.distance(p, c) <= 5 for _, c in near))
        dist = bfs(p)
        for o in range(1, 1600):
            x, y = divmod(o, 40)
            sh = lambda c: (c % 40 + x) % 40 + 40 * ((c // 40 + y) % 40)
            true_v.append(mean(sh(c) in first for c in vis))
            if blk: true_b.append(mean(req[sh(c)] == (1 if kk == 1 else 0) for kk, c in blk))
            ds = [dist[sh(c)] for _, c in near]
            local_m.append(sum(d <= 5 for d in ds)); nearestm.append(min(ds))
print('7 NEAR(100): facts within 5 steps of the newcomer, mean', round(mean(local_n), 1), '| MISPLACED(100), all offsets, mean', round(mean(local_m), 1), 'median', median(local_m))
print('  offsets that leave nothing within 5 steps', round(100 * mean(d > 5 for d in nearestm), 1), '%')
print('  shifted visited marks that are true anyway', round(100 * mean(true_v), 1), '% | shifted block marks true anyway', round(100 * mean(true_b), 1), '%')

# 8 integration: MISPLACED knowledge against search.py's own end check
viol = 0
for s, (m, k, b, g, pos, req, first) in snaps:
    v, _, _ = H.unpack(H.handover(m, 0, pos[0], 'MISPLACED', 100, 1), 0)
    viol += not v <= first
print('8 MISPLACED(100) breaks know <= first in', viol, 'of', len(snaps), 'snapshots; NEAR in', sum(not H.unpack(H.handover(m, 0, pos[0], 'NEAR', 100), 0)[0] <= first for _, (m, k, b, g, pos, req, first) in snaps))
print('9 unpack on bad masks: bit 4805 ->', H.unpack(1 << 4805, 0), '| negative ->', H.unpack(-5, 0))
print('  walker\'s own cell known to NONE / NEAR(1):', all(pos[0] in H.unpack(H.handover(m, 0, pos[0], 'NEAR', 1), 0)[0] for _, (m, k, b, g, pos, *_) in snaps))
