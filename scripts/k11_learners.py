"""K11: searchers that learn which ground is rich, with a hub that dies and a rule that changes. docs/PREREG_2026-12-28b.md.
python scripts/k11_learners.py [--sabotage]. Exit 0 only for the recorded outcome. Standard library only, about four minutes."""
import hashlib, json, multiprocessing, random, sys
from statistics import mean, stdev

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


HUB = {"talk": "hub"}
DEAD = {"talk": "hub", "dies": 200}
ARMS = {"BLIND": {**HUB, "learn": False}, "FRESH": {**HUB, "keep": 0}, "HUB RARE a tenth": {**HUB, "every": 20, "keep": 0.1}}
for name, how in (("SOLO", {"talk": None}), ("RING", {"talk": "ring"}), ("HUB", HUB), ("HUB DIES", DEAD), ("BACKUP", {**DEAD, "backup": True})):
    ARMS[name + " all"], ARMS[name + " a tenth"] = how, {**how, "keep": 0.1}
STILL = ("BLIND", "FRESH", "HUB all", "HUB a tenth")
RUNS = range(100000, 100200)
RECORDED = "f33f7f1e826cd4fbb251e1f08eefeac00c2728d70d54b33c795143b037965d90"


def job(a):
    seed, arm, changes, honest = a
    return a[:3], run(seed, **ARMS[arm], change=3 if changes and honest else MISSIONS)


def main(argv):
    honest = argv != ["--sabotage"]
    if argv and honest:
        sys.exit("Usage: python scripts/k11_learners.py [--sabotage]")
    todo = [(s, a, c, honest) for a, c in [*((a, True) for a in ARMS), *((a, False) for a in STILL)] for s in RUNS]
    with multiprocessing.Pool() as pool:
        got = dict(pool.imap_unordered(job, todo, 8))
    table = {}
    for c in (True, False):
        print("\n%s: points of 100 per mission | all six, the last three | messages" % ("the rule changes after mission 3" if c else "the rule never changes"))
        for a in ARMS if c else STILL:
            rows = [got[s, a, c] for s in RUNS]
            v = [100 * mean(r[m] for r in rows) for m in range(6)]
            v += [mean(v), mean(v[3:]), mean(r[6] for r in rows)]
            table["%s %d" % (a, c)] = [round(x, 2) for x in v]
            print("%-18s%s | %.2f, %.2f | %.0f" % (a, "".join("%7.2f" % x for x in v[:6]), *v[6:]))

    def less(a, b, missions, c=True):  # a minus b, run by run: mean and standard error
        d = [100 * mean(got[s, a, c][m] - got[s, b, c][m] for m in missions) for s in RUNS]
        return mean(d), stdev(d) / len(d) ** 0.5

    gates = {"G1 before the change it makes no difference": all(got[s, "HUB all", True][:3] == got[s, "HUB all", False][:3] for s in RUNS),
             "G2 before the hub dies it makes no difference": all(got[s, h + k, True][:2] == got[s, "HUB" + k, True][:2] for s in RUNS for h in ("HUB DIES", "BACKUP") for k in (" all", " a tenth"))}
    print()
    for k, v in gates.items():
        print("%-48s%s" % (k, "PASS" if v else "FAIL"))
    if not all(gates.values()):
        print("INSUFFICIENT_EVIDENCE: a gate failed, no prediction is judged")
        return 1
    whole, after = range(6), range(3, 6)
    asked = [("P1", 1.5, 1, *less("HUB a tenth", "FRESH", [1])), ("P2", 20, 1, *less("HUB a tenth", "BLIND", whole)),
             ("P3", -2, -1, *less("HUB all", "BLIND", [3])), ("P4", -1, 1, *less("HUB a tenth", "HUB all", whole, False)),
             ("P5", -5, -1, *less("HUB DIES all", "SOLO all", after)), ("P6", -2, 1, *less("HUB DIES a tenth", "SOLO a tenth", after)),
             ("P7", -2, 1, *less("BACKUP a tenth", "HUB a tenth", after)), ("P8", 3, 1, *less("HUB a tenth", "HUB RARE a tenth", whole))]
    held = {}
    print()
    for k, limit, up, d, se in asked:
        held[k] = d >= limit if up > 0 else d <= limit
        print("%s  %-8s %+.2f, standard error %.2f, must be at %s %+.1f%s" % (k, "HELD" if held[k] else "REFUTED", d, se, "least" if up > 0 else "most", limit, ", close" if abs(d - limit) < 2 * se else ""))
    print("VERDICT %d of %d as registered" % (sum(held.values()), len(held)))
    digest = hashlib.sha256(json.dumps([held, table, sorted((*k, *(round(x, 9) for x in v)) for k, v in got.items())]).encode()).hexdigest()
    print("DIGEST %s" % digest)
    return 0 if honest and digest == RECORDED else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
