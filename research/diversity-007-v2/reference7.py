"""Second implementation of SKN-DIVERSITY-007, written from the rules in REGISTRATION.md in another style, to check search7.cpp.
Same author, so it is a cross-check and not an independent one. Slow: about a second a mission.
Usage: python3 reference7.py ROWS.csv [SEED ...]   compares every row of the given seeds (default: all) and prints the first differences."""
import csv, math, sys
import numpy as np

SIDE, WALKERS, TICKS = 64, 8, 160
MASK = (1 << 64) - 1

class Stream:
    """Mersenne twister, 64 bit, from its published recurrence."""
    def __init__(self, seed):
        x = [seed & MASK]
        for i in range(1, 312): x.append((6364136223846793005 * (x[-1] ^ x[-1] >> 62) + i) & MASK)
        self.x, self.i = x, 312
    def word(self):
        if self.i == 312:
            x = self.x
            for k in range(312):
                y = (x[k] & 0xFFFFFFFF80000000) | (x[(k + 1) % 312] & 0x7FFFFFFF)
                x[k] = x[(k + 156) % 312] ^ (y >> 1) ^ (0xB5026F5AA96619E9 if y & 1 else 0)
            self.i = 0
        y = self.x[self.i]; self.i += 1
        y ^= (y >> 29) & 0x5555555555555555; y ^= (y << 17) & 0x71D67FFFEDA60000; y ^= (y << 37) & 0xFFF7EEE000000000
        return (y ^ y >> 43) & MASK
    def unit(self): return (self.word() >> 11) / 9007199254740992.0
    def pick(self, n): return int(self.unit() * n)
    def shuffled(self, items):
        items = list(items)
        for last in range(len(items) - 1, 0, -1):
            j = self.pick(last + 1); items[last], items[j] = items[j], items[last]
        return items

def development(seed):
    return type(seed) is int and (72500000 <= seed < 72500512 or 72600000 <= seed < 72600256)

def make_world(seed, borders):
    if not development(seed): raise ValueError('reference restricted to published development seeds')
    s = Stream(seed); rates = s.shuffled([.55, .25, .10, .02]); kind, lottery = {}, {}
    cells = [(x, y) for y in range(SIDE) for x in range(SIDE)]
    for c in cells:
        kind[c] = None if s.unit() < .08 else s.pick(4); lottery[c] = s.unit()
    starts = s.shuffled([c for c in cells if kind[c] is not None and 26 <= c[0] < 38 and 26 <= c[1] < 38])[:WALKERS]
    for _ in range(WALKERS): s.unit()
    for _ in range(2): s.shuffled(range(WALKERS))
    draw = [[[s.unit() for _ in range(4)] for _ in range(WALKERS)] for _ in range(TICKS)]
    s = Stream(seed + 2 * 10**9); table = []
    for _ in range(4):
        before = s.shuffled(rates); when = 40 + s.pick(81); after = s.shuffled(rates); table.append((before, when, after))
        for _ in range(3): s.unit(); s.shuffled(rates)
    s = Stream(seed + 4 * 10**9); cut = (22 + s.pick(21), 22 + s.pick(21))
    s = Stream(seed + 5 * 10**9); move = (s.pick(SIDE), s.pick(SIDE))
    s = Stream(seed + 6 * 10**9); silent = []
    for _ in range(WALKERS):
        now = s.unit() < .3; line = []
        for _ in range(TICKS):
            line.append(now); u = s.unit(); now = (not u < 1 / 8) if now else u < (.3 / .7 * .125)
        silent.append(line)
    s = Stream(seed + 7 * 10**9); middles = [divmod(s.pick(SIDE * SIDE), SIDE)[::-1] for _ in range(4)]
    def ring(a, b): d = (a - b) % SIDE; return min(d, SIDE - d)
    def region(c):
        if borders == 'single': return 0
        if borders == 'blobs': return min(range(4), key=lambda q: (ring(c[0], middles[q][0]) ** 2 + ring(c[1], middles[q][1]) ** 2, q))
        o = move if borders == 'hidden' else (0, 0)
        return ((c[0] - o[0]) % SIDE >= cut[0]) + 2 * ((c[1] - o[1]) % SIDE >= cut[1])
    zone = {c: region(c) for c in cells}
    def chance(c, t):
        before, when, after = table[zone[c]]; return (before if t < when else after)[kind[c]]
    return dict(kind=kind, lottery=lottery, starts=starts, draw=draw, silent=silent, zone=zone, chance=chance)

SETTINGS = {  # layout, strength, reach in blocks, weight of the others' outcomes (None: outcomes of others are ignored)
    'blind': ('blind', 16, 0, None), 'own-plain': ('one', 16, 0, None), 'own-plain-2': ('one', 2, 0, None), 'own-near': ('near', 8, 3, None),
    'own-fixed': ('fixed', 16, 0, None), 'own-learned': ('learned', 16, 0, None), 'own-told': ('told', 8, 0, None),
    'all-one': ('one', 16, 0, 1), 'all-fixed': ('fixed', 16, 0, 1), 'all-learned': ('learned', 16, 0, 1), 'all-near': ('near', 16, 2, .5), 'all-told': ('told', 16, 0, 1),
    'own-near-16-2': ('near', 16, 2, None), 'all-near-8-3': ('near', 8, 3, .5), 'own-told-16': ('told', 16, 0, None)}

def halves(shift, c): return int((c[0] - 8 * (shift % 4)) % SIDE >= 32) + 2 * int((c[1] - 8 * (shift // 4)) % SIDE >= 32)

class Diary:
    """Keeps every report with its tick and recomputes the sums from the list, instead of fading stored numbers."""
    def __init__(self, layout, strength, reach, zone):
        self.layout, self.strength, self.zone, self.reports, self.now, self.best = layout, strength, zone, [], 0, 0
        self.misses = np.zeros(16)
        self.weights = {}
        for a in range(8):
            for b in range(8):
                d = math.hypot(min(a, 8 - a), min(b, 8 - b)); self.weights[a, b] = round(math.exp(-d / reach) * 2**30) / 2**30 if reach else 0
    def places(self, c):
        if self.layout == 'one': return (0,)
        if self.layout == 'told': return (self.zone[c],)
        if self.layout == 'fixed': return (halves(0, c),)
        if self.layout == 'learned': return tuple(halves(k, c) for k in range(16))
        return (c[0] // 8, c[1] // 8)
    def estimate(self, k, c, kind):
        if self.layout == 'blind': return .25
        here = self.places(c); n = f = 0.
        for when, place, what, hit, g in self.reports:
            if what != kind: continue
            if self.layout == 'near': w = self.weights[(place[0] - here[0]) % 8, (place[1] - here[1]) % 8]
            else: w = 1. if place[k] == here[k] else 0.
            w *= g * .94 ** (self.now - when); n += w; f += w * hit
        return (f + self.strength / 4) / (n + self.strength)
    def tick(self): self.now += 1; self.misses *= .99
    def note(self, c, kind, hit, g):
        if self.layout == 'blind': return
        if self.layout == 'learned':
            self.misses += [g * (self.estimate(k, c, kind) - hit) ** 2 for k in range(16)]; self.best = int(np.argmin(self.misses))
        self.reports.append((self.now, self.places(c), kind, hit, g))
        self.reports = [r for r in self.reports if self.now - r[0] < 700]

def mission(w, condition, arm):
    layout, strength, reach, others = SETTINGS[arm]; kind = w['kind']
    at, way = list(w['starts']), [None] * WALKERS; mine = [set() for _ in at]; known = [set() for _ in at]
    diary = [Diary(layout, strength, reach, w['zone']) for _ in at]; seen = set(); out = dict(finds=0, sent=0, lost=0, heard=0, learned=0, expected=0.)
    path = walk = 14695981039346656037
    steps = [(1, 0), (-1, 0), (0, 1), (0, -1)]
    for t in range(TICKS):
        target = []
        for i in range(WALKERS):
            diary[i].tick(); explore, tie, _, _ = w['draw'][t][i]
            around = [((at[i][0] + dx) % SIDE, (at[i][1] + dy) % SIDE) for dx, dy in steps]
            free = [j for j in range(4) if kind[around[j]] is not None and around[j] not in mine[i]] or [j for j in range(4) if kind[around[j]] is not None]
            if len(free) > 1 and explore >= .08:
                score = {j: diary[i].estimate(diary[i].best, around[j], kind[around[j]]) + (around[j] not in known[i]) + .04 * (j == way[i]) for j in free}
                top = max(score.values()); free = [j for j in free if top - score[j] <= 1e-12]
            j = free[int(tie * len(free))] if free else None
            target.append((at[i] if j is None else around[j], j))
        hits, fresh = [], []
        for i, (c, j) in enumerate(target):
            at[i], way[i] = c, j; p = w['chance'](c, t); first = c not in seen; seen.add(c); h = int(first and w['lottery'][c] < p)
            hits.append(h); fresh.append(c not in known[i]); mine[i].add(c); known[i].add(c); out['finds'] += h; out['expected'] += p * first
            path = ((path ^ (2 * (c[1] * SIDE + c[0] + 1) + h)) * 1099511628211) & MASK; walk = ((walk ^ (c[1] * SIDE + c[0] + 1)) * 1099511628211) & MASK
        through = []
        for i in range(WALKERS):
            gone = w['silent'][i][t] if condition == 'burst30' else w['draw'][t][i][2] < int(condition) / 100
            out['sent'] += fresh[i]; out['lost'] += fresh[i] and gone; through.append(fresh[i] and not gone)
        for j in range(WALKERS):
            if fresh[j]: diary[j].note(at[j], kind[at[j]], hits[j], 1); out['learned'] += layout != 'blind'
            for i in range(WALKERS):
                if through[i] and i != j and at[i] not in known[j]:
                    known[j].add(at[i]); out['heard'] += 1
                    if others is not None: diary[j].note(at[i], kind[at[i]], hits[i], others); out['learned'] += 1
    out.update(unique=len(seen), path=path, walk=walk); return out

def compare(rows, seeds=None, only=None, done=None):
    """Returns (rows checked, list of differences). done: missions already played here, by (borders, condition, arm, seed); they do not depend on the rows."""
    bad, n, worlds = [], 0, {}
    for r in rows:
        if seeds and int(r['seed']) not in seeds or only and not only(r): continue
        key = int(r['seed']), r['borders']; name = r['borders'], r['condition'], r['arm'], r['seed']; m = (done or {}).get(name)
        if m is None:
            if key not in worlds: worlds[key] = make_world(*key)
            m = mission(worlds[key], r['condition'], r['arm'])
            if done is not None: done[name] = m
        n += 1
        diff = {k: (r[k], m[k]) for k in ('path', 'walk', 'finds', 'unique', 'sent', 'lost', 'heard', 'learned') if int(r[k]) != m[k]}
        if abs(float(r['expected']) - m['expected']) > 1e-6: diff['expected'] = (r['expected'], m['expected'])
        if diff: bad.append((r['borders'], r['condition'], r['arm'], r['seed'], diff))
    return n, bad

if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    import os
    seeds = set(map(int, sys.argv[2:])); rows = [r for r in csv.DictReader(open(sys.argv[1])) if not seeds or int(r['seed']) in seeds]; parts = 4 * (os.cpu_count() or 1)
    with ProcessPoolExecutor() as pool: answers = list(pool.map(compare, [rows[i::parts] for i in range(parts)]))
    n, bad = sum(a[0] for a in answers), [b for a in answers for b in a[1]]
    print(n, 'rows compared,', len(bad), 'different'); [print(' ', b) for b in bad[:5]]; sys.exit(bool(bad) or not n)
