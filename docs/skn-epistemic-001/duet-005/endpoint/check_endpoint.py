"""Endpoint faults planted in the engine itself: which ones do the first 30 vectors see, and which do the X9 vectors see?

    python check_endpoint.py ENGINE_FOLDER at_vectors.json at_vectors_endpoint.json
"""
import json, math, sys
sys.path.insert(0, sys.argv[1])
import test_gemini_at as g
old, new = (json.load(open(p)) for p in sys.argv[2:4])
fsum = math.fsum


def after_step(change):
    class E(g.Base):
        def step(self):
            self.before = list(self.agents); super().step(); self.step_sums[-1] = change(self, self.step_sums[-1])
    return E


def reported(rows):
    class E(g.Base):
        def f_bar(self): return rows(self.step_sums)
    return E


def by_values(change):
    class E(g.Base):
        def endpoint_values(self): return change(self, super().endpoint_values())
    return E


class TruthBeforeTheShift(g.Base):
    def step(self):
        old_tables = None if self.t == 0 else [list(row) for row in self.land.tables]
        super().step()
        if old_tables: now, self.land.tables, self.land._cache = self.land.tables, old_tables, {}; self.step_sums[-1] = fsum(self.land.value(a.x) for a in self.agents); self.land.tables, self.land._cache = now, {}


FAULTS = {
    "ChatGPT's probe: pending newcomers taken out of the sum": after_step(lambda e, s: s - fsum(e.land.value(a.x) for a in e.agents if a.pending)),
    "pending newcomers missing in the values themselves": by_values(lambda e, v: {i: x for i, x in v.items() if not e.agents[i].pending}),
    "newcomers missing in their first step": after_step(lambda e, s: s - fsum(e.land.value(a.x) for a, b in zip(e.agents, e.before or e.agents) if a.inst != b.inst)),
    "the replaced agent counted instead of the newcomer": after_step(lambda e, s: fsum(e.land.value((b if a.inst != b.inst else a).x) for a, b in zip(e.agents, e.before or e.agents))),
    "claims counted instead of true values": after_step(lambda e, s: fsum(e.land.value(a.x) if a.f_hat is None else a.f_hat for a in e.agents)),
    "slot 15 left out": by_values(lambda e, v: {i: x for i, x in v.items() if i < 15}),
    "true values from before the shift": TruthBeforeTheShift,
    "step 20 counted as well": reported(lambda r: fsum(r[19:]) / (181 * 16)),
    "step 21 left out": reported(lambda r: fsum(r[21:]) / (179 * 16)),
    "step 200 left out": reported(lambda r: fsum(r[20:-1]) / (179 * 16)),
    "divided by 200 steps": reported(lambda r: fsum(r[20:]) / (200 * 16)),
    "all 200 steps averaged": reported(lambda r: fsum(r) / (200 * 16)),
}
failed = lambda doc, cls: [k for k, bad in g.run_all(doc, cls).items() if bad]
wrong = failed(old, g.Base) + failed(new, g.Base)
print("primary engine: all vectors pass" if not wrong else f"primary engine FAILS {wrong}")
seen_old = seen_new = 0
for name, cls in FAULTS.items():
    a, b = failed(old, cls), failed(new, cls); seen_old += bool(a); seen_new += bool(b)
    print("caught" if b else "MISSED", f"{name}: first 30 vectors {len(a)}, X9 {len(b)}")
print(f"{len(FAULTS)} endpoint faults. Seen by the first 30 vectors: {seen_old}. Seen by X9: {seen_new}")
sys.exit(bool(wrong) or seen_new != len(FAULTS))
