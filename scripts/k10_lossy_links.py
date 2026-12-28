"""K10: the eight searchers of examples/eight-searchers when messages get lost. docs/PREREG_2026-12-28.md.
python scripts/k10_lossy_links.py [--sabotage]. Exit 0 only for the recorded outcome. Standard library only, about two minutes."""
import hashlib, json, multiprocessing, os, random, sys
from statistics import mean, stdev

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "examples", "eight-searchers"))
import search

LOSS = (0, 0.2, 0.5, 0.8, 0.95)
ARMS = ("T", "ONCE", "THRICE", "ACK")
MAPS = [*range(1000, 1256), *range(11000, 11256)]
RECORDED = "51b959406e3b282e03324080dede55da43e970a3b8f608c6d717488a3f64de76"
nbr, VISIT = search.nbr, (1 << 1600) - 1


def world(seed):  # as in search.run
    r = random.Random(seed)
    req = [-1] * 800 + [0] * 400 + [1] * 400
    r.shuffle(req)
    pos = r.sample([z for z in search.cells if req[z] < 0], 8)
    if seed < 10000:
        return req, pos, set(r.sample(search.cells, 80))
    centers, targets = r.sample(search.cells, 8), set()
    while len(targets) < 80:
        z = r.choice(centers)
        targets.add(search.xy(z % 40 + round(r.gauss(0, 2)), z // 40 + round(r.gauss(0, 2))))
    return req, pos, targets


def step(i, at, know, blocked, gap, u):  # mode S/T of search.run
    options = nbr[at]
    ranks = [-1 if z in blocked else 0 if z in know else 2 if z in gap else 1 for z in options]
    best = max(ranks)
    ties = [z for z, v in zip(options, ranks) if v == best]
    k = int(u * len(ties))
    if best:
        return ties[k]
    seen, queue = {at, *ties}, [(v, v) for v in ties[k:] + ties[:k]]
    for v, first in queue:
        if v not in know:
            return first
        for w in nbr[v]:
            if w not in seen and w not in blocked:
                seen.add(w)
                queue.append((w, first))
    return ties[k]


def run(seed, arm, p, removed, honest=True):
    """[targets, cells, repeats, blocks, facts sent, confirmations sent]"""
    req, pos, targets = world(seed)
    know, blocked, gap = ([set() for _ in range(8)] for _ in range(3))
    mask = [0] * 8                                    # all a walker knows, one bit per fact
    walk, air = random.Random(70000 + seed), random.Random(900000 + seed)
    first, repeats, blocks, facts, confirmations = set(), 0, 0, 0, 0
    links = [(i, (i + s) % 8) for i in range(8) for s in (1, 7)]
    sent = {k: [] for k in links}                     # ONCE, THRICE: what went out in the last ticks
    offered = {k: 0 for k in links}                   # facts ever put on this link
    known = {k: 0 for k in links}                     # what i may assume j has: confirmed by j or heard from j
    waiting = {k: {} for k in links}                  # ACK: tick -> facts not yet confirmed
    owed = {k: [] for k in links}                     # ACK: messages heard on (i, j) that j must confirm
    live = range(8)
    for t in range(160):
        if t == 80 and removed:
            live = range(2, 8)
        for i in range(8):
            u = walk.random()
            if i not in live:
                continue
            z = step(i, pos[i], know[i], blocked[i], gap[i], u)
            if req[z] in (-1, i % 2):
                pos[i] = z
                know[i].add(z)
                repeats += z in first
                first.add(z)
                mask[i] |= 1 << z
            else:
                blocked[i].add(z)
                blocks += 1
                mask[i] |= 1 << z + 1600 * (1 + i % 2)
        dice = {k: air.random() for k in links}       # drawn in every arm, so that all arms meet the same losses
        old, mail = mask[:], []
        for i in live:
            if arm == "S":
                break
            for side in (1, -1):
                j = (i + side) % 8
                k = i, j
                through = not honest or dice[k] >= p
                if arm == "T":                        # the free look, and the ring closes over the gap
                    while j not in live:
                        j = (j + side) % 8
                    out, tags = old[i] & ~old[j], []
                elif arm == "ACK":
                    late = [s for s in waiting[k] if s <= t - 2]
                    out = old[i] & ~offered[k]
                    for s in late:
                        out |= waiting[k].pop(s)
                    out &= ~known[k]
                    tags, owed[j, i] = owed[j, i], []
                    confirmations += len(tags)
                    if out:
                        waiting[k][t] = out
                else:
                    new = old[i] & ~offered[k] & ~known[k]
                    sent[k] = (sent[k] + [new])[-(1 if arm == "ONCE" else 3):]
                    out, tags = 0, []
                    for x in sent[k]:
                        out |= x
                if arm != "T":
                    offered[k] |= out
                facts += out.bit_count()
                if through and j in live and (out or tags):
                    mail.append((i, j, out, tags))
        for i, j, out, tags in mail:
            if arm != "T":
                known[j, i] |= out                    # j heard it from i: no need to send it back
                for s in tags:                        # i confirms what j sent at tick s
                    known[j, i] |= waiting[j, i].pop(s, 0)
                if arm == "ACK" and out:
                    owed[i, j].append(t)
            fresh = out & ~mask[j]
            mask[j] |= fresh
            while fresh:
                bit = fresh & -fresh
                fresh -= bit
                kind, z = divmod(bit.bit_length() - 1, 1600)
                (know if not kind else blocked if kind - 1 == j % 2 else gap)[j].add(z)
    assert len(first) + repeats + blocks == (1120 if removed else 1280)
    assert all(m & VISIT & ~sum(1 << z for z in first) == 0 for m in mask)
    return [len(targets & first), len(first), repeats, blocks, facts, confirmations]


def job(a):
    return a[:4], run(*a)


def main(argv):
    honest = argv != ["--sabotage"]
    if argv and honest:
        sys.exit("Usage: python scripts/k10_lossy_links.py [--sabotage]")
    same = all(run(s, m, 0, c)[:5] == [search.run(s, m, c)[0][x] for x in (0, 1, 3, 4, 5)]
               for s in (*MAPS[:8], *MAPS[-8:]) for m in "ST" for c in (0, 1))
    todo = [(s, a, p, c, honest) for c in (0, 1) for a, p in [("S", 0), *((a, p) for a in ARMS for p in LOSS)] for s in MAPS]
    with multiprocessing.Pool() as pool:
        got = dict(pool.imap_unordered(job, todo, 64))

    def col(a, p, c, x=0, maps=MAPS):
        return [got[s, a, p, c][x] for s in maps]

    def gain(a, p, c):
        s = mean(col("S", 0, c))
        return (mean(col(a, p, c)) - s) / (mean(col("T", 0, c)) - s)

    table = {}
    for c in (0, 1):
        print("\n%s: targets of 80 (gain kept) | facts sent, confirmations; S alone %.2f" % (("all eight", "two stop at tick 80")[c], mean(col("S", 0, c))))
        print("%-7s" % "lost" + "".join("%-32s" % a for a in ARMS))
        for p in LOSS:
            row = []
            for a in ARMS:
                v = table["%s %s %d" % (a, p, c)] = [round(mean(col(a, p, c)), 3), round(gain(a, p, c), 3), round(mean(col(a, p, c, 4)), 1), round(mean(col(a, p, c, 5)), 1)]
                row.append("%-32s" % ("%.2f (%4.0f%%) | %.0f, %.0f" % (v[0], 100 * v[1], v[2], v[3])))
            print(("%-7s" % ("%.0f%%" % (100 * p)) + "".join(row)).rstrip())
    gates = {"G1 S and T are those of search.py": same,
             "G2 without losses all four walk alike": all(col(a, 0, 0) == col("T", 0, 0) and col(a, 0, 0, 1) == col("T", 0, 0, 1) for a in ARMS),
             "G3 there is a gain to keep": mean(col("T", 0, 0)) - mean(col("S", 0, 0)) >= 3}
    print()
    for k, v in gates.items():
        print("%-40s%s" % (k, "PASS" if v else "FAIL"))
    if not all(gates.values()):
        print("INSUFFICIENT_EVIDENCE: a gate failed, no prediction is judged")
        return 1
    low = []
    for name, maps in (("uniform", MAPS[:256]), ("clustered", MAPS[256:])):
        d = [a - b for a, b in zip(col("ACK", 0.95, 0, 0, maps), col("S", 0, 0, 0, maps))]
        se = stdev(d) / len(d) ** 0.5
        low.append(mean(d) - 2 * se)
        print("ACK at 95%% lost minus silence, %-10s %.2f, standard error %.2f" % (name, mean(d), se))
    d = [a - b for a, b in zip(col("THRICE", 0.5, 0), col("ACK", 0.5, 0))]
    print("THRICE minus ACK at 50%% lost: %.2f, standard error %.2f" % (mean(d), stdev(d) / len(d) ** 0.5))
    held = {"P1": gain("ACK", 0.5, 0) >= 0.90, "P2": gain("ONCE", 0.5, 0) < 0.60, "P3": mean(d) >= -0.5,
            "P4": mean(col("THRICE", 0.5, 0, 4)) < mean(col("ACK", 0.5, 0, 4)), "P5": gain("ACK", 0, 1) >= 0.90, "P6": min(low) > 0}
    print()
    for k, v in held.items():
        print("%s  %s" % (k, "HELD" if v else "REFUTED"))
    print("VERDICT %d of %d as registered" % (sum(held.values()), len(held)))
    digest = hashlib.sha256(json.dumps([held, table, sorted((*k, *v) for k, v in got.items())]).encode()).hexdigest()
    print("DIGEST %s" % digest)
    return 0 if honest and digest == RECORDED else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
