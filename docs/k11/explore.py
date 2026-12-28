import random
from statistics import mean
N, KINDS, RATES, MISSIONS, TICKS, SIGHT = 40, 5, (0.18, 0.07, 0.03, 0.015, 0.005), 6, 80, 6
AROUND = sorted((abs(a) + abs(b), a, b) for a in range(-SIGHT, SIGHT + 1) for b in range(-SIGHT, SIGHT + 1) if 0 < abs(a) + abs(b) <= SIGHT)
CELLS = N * N
NEAR = [[(d, (x + a) % N + N * ((y + b) % N)) for d, a, b in AROUND] for y in range(N) for x in range(N)]


def world(r, rate):
    centers = [(r.randrange(N), r.randrange(N), k % KINDS) for k in range(40)]
    gap = lambda a, b: min((a - b) % N, (b - a) % N)
    kind = [min((gap(x, cx) ** 2 + gap(y, cy) ** 2, i) for i, (cx, cy, _) in enumerate(centers))[1] % KINDS for y in range(N) for x in range(N)]
    return kind, [r.random() < rate[k] for k in kind], [r.randrange(CELLS) for _ in range(8)]


def toward(a, b):
    ax, ay, bx, by = a % N, a // N, b % N, b // N
    dx, dy = (bx - ax + N // 2) % N - N // 2, (by - ay + N // 2) % N - N // 2
    if abs(dx) >= abs(dy):
        return (ax + (1 if dx > 0 else -1)) % N + N * ay
    return ax + N * ((ay + (1 if dy > 0 else -1)) % N)


def run(seed, talk, learn=True, keep=1.0, every=1, dies=None, backup=False, change=3):
    """share of the targets found, per mission"""
    r, walk = random.Random(seed), random.Random(50000 + seed)
    rate = list(RATES); r.shuffle(rate)
    memory = [[[0.0, 0.0] for _ in range(KINDS)] for _ in range(8)]
    out, facts = [], 0
    for m in range(MISSIONS):
        if m == change:
            old = rate[:]
            while rate == old or rate.index(max(rate)) == old.index(max(old)): r.shuffle(rate)
        kind, target, pos = world(r, rate)
        know = [0] * 8; goal = [None] * 8; seen = 0
        count = [[c[:] for c in memory[i]] for i in range(8)]
        def hear(i, new):
            know[i] |= new
            while new:
                b = new & -new; new -= b; z = b.bit_length() - 1
                c = count[i][kind[z]]; c[0] += 1; c[1] += target[z]
        for i in range(8): hear(i, 1 << pos[i]); seen |= 1 << pos[i]
        for t in range(TICKS):
            for i in range(8):
                u = walk.random()
                if goal[i] is None or know[i] >> goal[i] & 1 or goal[i] == pos[i]:
                    worth = [(h + 0.5) / (n + 8) if learn else 1 for n, h in count[i]]
                    best, pick = 0, []
                    for d, z in NEAR[pos[i]]:
                        if not know[i] >> z & 1:
                            v = worth[kind[z]] / d
                            if v > best + 1e-12: best, pick = v, [z]
                            elif v > best - 1e-12: pick.append(z)
                    goal[i] = pick[int(u * len(pick))] if pick else int(u * CELLS)
                    if goal[i] == pos[i]: goal[i] = NEAR[pos[i]][0][1]
                pos[i] = z = toward(pos[i], goal[i])
                if not know[i] >> z & 1: hear(i, 1 << z)
                seen |= 1 << z
            now = m * TICKS + t
            how = talk if dies is None or now < dies else ("ring" if backup else None)
            if how and (now + 1) % every == 0 or (how == "ring"):
                old = know[:]
                every_one = 0
                for x in old: every_one |= x
                for i in range(8):
                    new = (every_one if how == "hub" else old[i - 1] | old[(i + 1) % 8]) & ~know[i]
                    facts += new.bit_count(); hear(i, new)
        memory = [[[n * keep, h * keep] for n, h in c] for c in count]
        out.append(sum(target[z] for z in range(CELLS) if seen >> z & 1) / max(1, sum(target)))
    return out + [facts]
ARMS = {"BLIND hub": dict(talk="hub", learn=False), "SOLO": dict(talk=None), "RING": dict(talk="ring"), "HUB": dict(talk="hub"),
 "HUB FRESH": dict(talk="hub", keep=0), "HUB FADE .1": dict(talk="hub", keep=.1), "HUB rare20": dict(talk="hub", every=20), "HUB DIES": dict(talk="hub", dies=200), "BACKUP": dict(talk="hub", dies=200, backup=True)}
def job(a): return a, run(a[0], **ARMS[a[1]])
if __name__ == "__main__":
    import multiprocessing, sys, time
    n = int(sys.argv[1]); t = time.time()
    with multiprocessing.Pool() as p: g = dict(p.imap_unordered(job, [(s, a) for s in range(n) for a in ARMS], 8))
    for a in ARMS:
        rows = [g[s, a] for s in range(n)]
        print("%-12s" % a, *("%6.2f" % (100 * mean(x[k] for x in rows)) for k in range(6)), "| mean %.2f" % (100 * mean(mean(x[:6]) for x in rows)), "facts %.0f" % mean(x[6] for x in rows))
    print(time.time() - t)
