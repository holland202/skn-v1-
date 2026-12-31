"""Development stand-ins only. Execute directly, never imported by the study."""
import itertools as it
import json
import math
import platform
import random
import time
import scipy
from scipy.stats import t
from statistics import mean, stdev


def check(name, fn, expected, faults):
    for fault in ["intact", *faults]:
        start = time.perf_counter_ns()
        observed = fn(fault)
        ok = (observed == expected) == (fault == "intact")
        print(json.dumps(dict(case=name, variant=fault, observed=observed,
                              expected_intact=expected, pass_check=ok,
                              ns=time.perf_counter_ns()-start)))
        if not ok:
            failures.append((name, fault))


def ring(fault):
    counts = {6: 0, 8: 0}
    for pair in it.combinations(range(16), 2):
        edges = {(i, j) for i in pair for j in range(16)
                 if j not in pair and min(abs(i-j), 16-abs(i-j)) in (1, 2)}
        counts[len(edges)] += 1
        for shift in range(16):
            for order in (pair, pair[::-1]):
                victims = [(i+shift) % 16 for i in order]
                tape = {(i+shift) % 16: i+100 for i in pair}
                for k, v in enumerate(victims):
                    draw = pair[k]+100 if fault == "sequential" else tape[v]
                    if draw != order[k]+100:
                        return "draw mismatch"
                got = {((v-shift) % 16, (v+d-shift) % 16)
                       for v in victims for d in (-2, -1, 1, 2)
                       if fault == "victim sends" or (v+d) % 16 not in victims}
                if got != edges:
                    return "edge mismatch"
                for a in range(6):
                    charge = 0 if a == 0 else 46*(8 if fault == "constant" else len(got))
                    if charge != (46*len(edges) if a else 0):
                        return "traffic mismatch"
    return [counts[6], counts[8], 6*46*18, 8*46*18]


def select(fault):
    for offers in it.permutations([(3,.8), (1,.8), (2,.8), (4,.2)]):
        key = lambda p: (-p[1], 0 if fault == "arrival" else p[0])
        a3 = min(offers, key=key)
        a5 = max(offers, key=key) if fault == "alternate" else min(offers, key=key)
        if a3 != (1,.8) or a3 != a5:
            return "selection mismatch"
    measurement = .1
    refuse = abs(measurement-a3[1]) > 2.5*math.sqrt(2)*.015
    return [refuse, a5[0], measurement]


def frames(fault):
    seen, accepted = set(), []
    for token, valid in [(7, False), (7, True), (7, True)]:
        if token in seen and fault not in ("no replay", "both"):
            continue
        if fault in ("early", "both"):
            seen.add(token)
        if valid:
            seen.add(token)
            accepted.append(token)
    return accepted


def nk(fault):
    rng = random.Random(811)
    tables = [[rng.random() for _ in range(128)] for _ in range(20)]
    for _ in range(64):
        x = rng.randrange(1 << 20)
        bits = format(x, "020b") * 2
        ref = math.fsum(row[int(bits[i:i+7], 2)] for i, row in enumerate(tables))/20
        total = 0
        for i in range(19 if fault == "skip" else 20):
            key = 0
            for j in range(7):
                pos = (i-j if fault == "reverse" else i+j) % 20
                key = 2*key + ((x >> (19-pos)) & 1)
            total += tables[i][key]
        if abs(total/20-ref) > 1e-14:
            return "wrong mean"
    return 64


def budget(fault):
    q = [1 for step in range(200) for slot in range(16)]
    if fault in ("double", "both"):
        q[0] += 1
    if fault in ("missing", "both"):
        q[1] -= 1
    return [min(q), max(q), sum(q), 600*sum(q)]


def score(fault, center=.012):
    data = [(i, center+(-1)**i*.0062*math.sqrt(.99)) for i in range(100)]
    if fault == "missing":
        data.pop()
    if fault == "duplicate":
        data[-1] = data[0]
    if fault == "nonfinite":
        data[0] = (0, math.nan)
    if fault == "constant":
        data = [(i, center) for i in range(100)]
    if len(data) != 100 or set(dict(data)) != set(range(100)):
        return "invalid"
    values = [v for i,v in data]
    if not all(map(math.isfinite, values)) or not stdev(values):
        return "invalid"
    family = 5 if fault == "five" else 6
    tails = 1 if fault == "one tail" else 2
    width = t.ppf(1-.01/(family*tails), 99)*stdev(values)/10
    margin = 0 if fault == "zero" else .010
    delta = (mean(values)-margin)*(-1 if fault == "direction" else 1)
    return "support" if delta > width else "refute" if delta < -width else "insufficient"


def ledger(fault):
    baseline = random.Random(882).sample(range(1000), 4)
    for boundary in range(1,5):
        rng = random.Random(882)
        tape = rng.sample(range(1000), 4)
        original = tuple(tape[:boundary])
        state = json.dumps([boundary, original])
        n, prefix = json.loads(state)
        if fault == "corrupt":
            prefix[0] += 1
        if prefix != tape[:n]:
            return "invalid checkpoint"
        if fault == "duplicate":
            n -= 1
        if fault == "logging" and n < 4:
            n += 1
        if prefix + tape[n:] != baseline or tuple(prefix) != original:
            return "diverged"
    return 4


if __name__ == "__main__":
    failures = []
    print(json.dumps(dict(python=platform.python_version(), scipy=scipy.__version__)))
    check("ring", ring, [32,88,4968,6624], ["sequential","victim sends","constant"])
    check("selection", select, [True,1,.1], ["arrival","alternate"])
    check("frames", frames, [7], ["early","no replay","both"])
    check("NK", nk, 64, ["skip","reverse"])
    check("queries", budget, [1,1,3200,1920000], ["double","missing","both"])
    check("interval", score, "insufficient", ["five","one tail","zero"])
    check("input", score, "insufficient", ["missing","duplicate","nonfinite","constant"])
    check("direction", lambda f: score(f,.016), "support", ["direction"])
    check("resume", ledger, 4, ["duplicate","corrupt","logging"])
    print(json.dumps(dict(failures=failures)))
    raise SystemExit(int(bool(failures)))
