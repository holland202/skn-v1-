"""Which endpoint faults does each set of vectors see? Faults named by Gemini on 2026-12-31, and some of mine.

    python check_world.py ENGINE_FOLDER at_vectors_endpoint.json at_vectors_world.json
Most of them change only the number that a whole run reports, so the step sums that a test can read stay right.
The last column is the world that Gemini describes in its section 3, built here from its text. There a fault counts as seen if the reported mean changes.
"""
import dataclasses, json, math, sys
import numpy as np
sys.path.insert(0, sys.argv[1])
import test_gemini_at as g
from skn_tapes import Tape
x9, x10 = (json.load(open(p)) for p in sys.argv[2:4])
fsum = math.fsum


class Keeps(g.Base):
    """The primary engine, which also remembers what the faults below need."""
    def step(self):
        before = list(self.agents); tables = [list(q) for q in self.land.tables]; super().step()
        self.rows = getattr(self, "rows", []); self.rows.append(dict(v=[self.land.value(a.x) for a in self.agents], pending=[a.pending for a in self.agents],
            old=[self.land.value(a.x) for a in before or self.agents], claim=[a.f_hat for a in self.agents], new=[bool(before) and a.inst != b.inst for a, b in zip(self.agents, before or self.agents)]))


def mean_of(per_step, name, first=21, last=200, arm=None):
    """The reported mean is worked out again from the 16 values of each step, with a fault in it."""
    class F(Keeps):
        def f_bar(self):
            if arm and self.arm != arm: return super().f_bar()
            self.alive(); rows = self.rows[first - 1:last]
            return fsum(per_step(q) for q in rows) / len(rows)
    F.__name__ = name; return F


def steps(chosen, name, arm=None, divide=2880):
    class F(Keeps):
        def f_bar(self):
            if arm and self.arm != arm: return super().f_bar()
            return fsum(self.step_sums[t - 1] * w for t, w in chosen(self).items()) / divide
    F.__name__ = name; return F


avg = lambda v: fsum(v) / len(v)
usual = {t: 1 for t in range(21, 201)}
EPOCHS = range(20, 200, 10)


def copies(which):
    """Step t reports the sum of step t - 1."""
    def chosen(e):
        w = dict.fromkeys(range(20, 201), 0)
        for t in range(21, 201): w[t - 1 if t in which(e) else t] += 1
        return w
    return chosen


def narrow(kind):
    class F(Keeps):
        def f_bar(self):
            if kind == "float32":
                s = np.float32(0)
                for q in self.rows[20:]:
                    for v in q["v"]: s = np.float32(s + np.float32(v))
                return float(s) / 2880
            s = 0.0
            for q in self.rows[20:]:
                for v in q["v"]: s += v
            return s / 2880
    return F


FAULTS = [
    ("Gemini, cancelling: steps 19 and 20 in, 198 and 199 out", steps(lambda e: {t: 1 for t in range(19, 201) if t not in (198, 199)}, "f")),
    ("Gemini, weights: steps 21 to 199 count more or less, same total", steps(lambda e: {t: 1 + (0.5 if t % 2 else -0.5) * (21 <= t <= 198) for t in range(21, 201)}, "f")),
    ("Gemini, copies: a replacement step reports the step before it, except step 30", steps(copies(lambda e: set(EPOCHS) - {20, 30}), "f")),
    ("Gemini, copies: a step with a shift reports the step before it, except 21, 31 and 200", steps(copies(lambda e: set(e.tape.shifts) - {21, 31, 200}), "f")),
    ("Gemini, A2 only: all 200 steps averaged", steps(lambda e: {t: 1 for t in range(1, 201)}, "f", arm="A2", divide=3200)),
    ("Gemini, inside the mean: pending newcomers left out", mean_of(lambda q: avg([v for v, p in zip(q["v"], q["pending"]) if not p]), "f")),
    ("Gemini, inside the mean: positions from before the step", mean_of(lambda q: avg(q["old"]), "f")),
    ("Gemini, inside the mean: the best agent only", mean_of(lambda q: max(q["v"]), "f")),
    ("Gemini, inside the mean: the worst agent only", mean_of(lambda q: min(q["v"]), "f")),
    ("Gemini, inside the mean: slot 0 only", mean_of(lambda q: q["v"][0], "f")),
    ("Gemini, precision: running total in float32", narrow("float32")),
    ("Gemini, precision: plain running total in float64", narrow("plain")),
    ("mine: newcomers left out in their first step", mean_of(lambda q: avg([v for v, n in zip(q["v"], q["new"]) if not n]), "f")),
    ("mine: pending newcomers count half", mean_of(lambda q: fsum(v * (0.5 if p else 1) for v, p in zip(q["v"], q["pending"])) / fsum(0.5 if p else 1 for p in q["pending"]), "f")),
    ("mine: the median agent", mean_of(lambda q: avg(sorted(q["v"])[7:9]), "f")),
    ("mine: slot 0 counted twice, slot 15 never", mean_of(lambda q: avg([q["v"][0]] + q["v"][:15]), "f")),
    ("mine: step 21 counted twice, step 22 never", steps(lambda e: {**usual, 21: 2, 22: 0}, "f")),
    ("mine: A4 only, step 20 in and step 199 out", steps(lambda e: {**usual, 20: 1, 199: 0}, "f", arm="A4")),
]


def ramp(victims):
    """Gemini's world: table 0 looks at bit 0 only, the other 19 are zero, no noise, no false readings, bit 1 flips."""
    low = lambda t: 0.0 if t < 20 else 0.40 if t == 20 else 0.20 + 0.000015 * t * t
    table = lambda t: [low(t) + (0.20 if u & 1 else 0.0) for u in range(128)]
    zero = [0.0] * 128
    grid = lambda v: [[v] * 16 for _ in range(200)]
    return Tape("ramp", [table(1)] + [list(zero) for _ in range(19)], {t: ([0], [table(t)]) for t in range(2, 201)}, grid(0.99), grid(0.0), grid(0.5),
                victims, grid(4), [4 if s == 0 else 5 for s in range(16)], grid(1), master=1)


VICTIMS = {"one replacement at step 30": {30: [5, 10]}, "all 18 replacements": {t: sorted({(t // 10 * 3) % 16, (t // 10 * 3 + 7) % 16}) for t in EPOCHS}}
runs = lambda cls: {(k, a): cls(ramp(v), a, g.CFG).run().f_bar() for k, v in VICTIMS.items() for a in ("A0", "A1", "A2", "A3", "A4", "A5")}
truth = runs(Keeps)
refused, largest = 0, 0.0
for v in VICTIMS.values():
    for a in ("A3", "A4"):
        e = Keeps(ramp(v), a, g.CFG).run(); refused += sum(q["decision"] == "REFUSE_RESIDUAL" for q in e.events)
        seen = {(t, s): r for t, s, _, r in e.sensor.log}
        largest = max([largest] + [abs(seen[q["t"], q["slot"]] - q["best"].f_hat) for q in e.events if q["best"] is not None])
print(f"Gemini's ramp world, A3 and A4: refusals {refused}, largest residual {largest:.4f}, limit {g.CFG.theta_res:.4f}")

failed = lambda doc, cls: [k for k, bad in g.run_all(doc, cls).items() if bad]
for doc in (x9, x10):
    wrong = failed(doc, Keeps); print("primary engine:", f"FAILS {wrong}" if wrong else f"all {len(doc['vectors'])} pass")
total = [0, 0, 0]
print("seen by X9 | by X10 | in Gemini's ramp world | fault")
for name, cls in FAULTS:
    a, b, r = len(failed(x9, cls)), len(failed(x10, cls)), sum(v != truth[k] for k, v in runs(cls).items())
    for i, n in enumerate((a, b, r)): total[i] += bool(n)
    print(f"{a:3} of 11 | {b} of 6 | {r:2} of 12 | {name}")
print(f"{len(FAULTS)} faults. Seen by X9: {total[0]}. Seen by X10: {total[1]}. Seen in Gemini's ramp world: {total[2]}")
sys.exit(total[1] != len(FAULTS))
