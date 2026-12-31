import sys, random
from oracle import *
sys.path.insert(0, str(EX))
from handover import handover, unpack
from handover_phase import State, packet_seed
from handover_runner import ARMS, World, run_fixture
O = patched(); part, parts = int(sys.argv[2]), int(sys.argv[3])
def mine(masks, w, pos, arm, b, seed):
    """My own selection, on sets of (kind, x, y)."""
    dec = lambda m: {(f // 1600, f % 1600 % 40, f % 1600 // 40) for f in range(4800) if m >> f & 1}
    if arm == 'NONE': return set()
    if arm == 'VETERAN': return dec(masks[w])
    pool = set().union(*(dec(m) for m in masks[2:]))
    if arm == 'FULL': return pool
    X, Y = pos % 40, pos // 40; r = random.Random(seed)
    d = lambda f: min((f[1] - X) % 40, (X - f[1]) % 40) + min((f[2] - Y) % 40, (Y - f[2]) % 40)
    order = sorted(pool, key=lambda f: (f[0], f[2], f[1]))
    if arm == 'RANDOM': r.shuffle(order); return set(order[:b])
    if arm == 'VISITED': order = [f for f in order if f[0] == 0]
    near = sorted(order, key=d)[:b]
    if arm == 'MISPLACED': s = r.randrange(1, 1600); return {(k, (x + s // 40) % 40, (y + s % 40) % 40) for k, x, y in near}
    if arm == 'ROTATED':
        t = r.randrange(1, 4); rot = {1: lambda a, c: (-c, a), 2: lambda a, c: (-a, -c), 3: lambda a, c: (c, -a)}[t]
        out = set()
        for k, x, y in near: a, c = rot(x - X, y - Y); out.add((k, (X + a) % 40, (Y + c) % 40))
        return out
    return set(near)
n = bad = runs = diff = 0
for k, (name, fix) in enumerate(worlds()):
    if k % parts != part: continue
    g = random.Random(fix[2]); draws = tuple(g.random() for _ in range(1280)); seeds = tuple(packet_seed('duet fixture', k, i) for i in (0, 1))
    res, pre, hist = run_fixture(World(fix[0], fix[1], frozenset(range(0, 1600, 20)), draws), seeds, capture=True); snap = pre[-1][0]
    for arm, b in ARMS:
        box = []
        for i in (0, 1):
            m = handover(snap.masks, i, snap.positions[i], arm, b, seed=seeds[i]); n += 1
            want = mine(snap.masks, i, snap.positions[i], arm, b, seeds[i]); val = sum(1 << (q * 1600 + x + 40 * y) for q, x, y in want); bad += val != m; box.append(val)
        def hand(pos, masks, know, blocked, gap, first):
            for i in (0, 1): masks[i] = box[i]; know[i], blocked[i], gap[i] = unpack(box[i], i)
        O.FIX, O.LOG, O.HAND = fix, [], hand; O.run(0, 'T', False); runs += 1
        got = [(s.positions, s.masks, set(s.visited), a) for s, a, f in pre + hist[arm, b]]
        diff += got != [(p, mm, set(first), tr) for p, mm, first, tr, sent in O.LOG]
print(f'part {part}: {n} packets, {bad} differ; {runs} full 160-step runs, {diff} differ')
