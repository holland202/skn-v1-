"""Run the X8 vectors on the primary engine, then on 15 copies with one planted fault each.  python check_labels.py ENGINE_FOLDER at_vectors_labels.json"""
import json, math, sys
sys.path.insert(0, sys.argv[1])
import test_gemini_at as g
doc = json.load(open(sys.argv[2]))
NAMES = ["REPLAY_STEP_MISMATCH", "INVALID_NEIGHBOR_SENDER", "REPLAY_DUPLICATE_SENDER", "STATE_BITS_INVALID", "VALUE_INVALID", "MEASUREMENT_STEP_INVALID", "MEASURER_INVALID"]
failed = lambda cls: [k for k, why in g.run_all(doc, cls).items() if why]


def swapped(n):
    order = list(range(7)); order[n], order[n + 1] = order[n + 1], order[n]
    class E(g.Base):
        def refuse_payload(self, t, i, c, seen):
            bad = [c.send_step != t, c.sender not in self.neighbors(i), c.sender in seen, bool(c.x >> 20),
                   not (math.isfinite(c.f_hat) and 0 <= c.f_hat <= 1), not 1 <= c.t_meas < t, c.orig > 254]
            return next((NAMES[k] for k in order if bad[k]), None)
    return E


def without(name):
    class E(g.Base):
        def refuse_payload(self, t, i, c, seen):
            why = super().refuse_payload(t, i, c, seen); return None if why == name else why
    return E


class Merged(g.Base):                    # the names the reference engine uses today
    def refuse_payload(self, t, i, c, seen):
        why = super().refuse_payload(t, i, c, seen)
        return {"STATE_BITS_INVALID": "INVALID_CLAIM", "VALUE_INVALID": "INVALID_CLAIM", "MEASUREMENT_STEP_INVALID": "INVALID_PROVENANCE", "MEASURER_INVALID": "INVALID_PROVENANCE"}.get(why, why)


class Blocks(g.Base):
    def refuse_payload(self, t, i, c, seen):
        why = super().refuse_payload(t, i, c, seen); seen.add(c.sender); return why


bad = failed(g.Base)
print("primary engine:", len(doc["vectors"]) - len(bad), "of", len(doc["vectors"]), "pass", *bad)
faults = {f"swapped: {NAMES[n]} and {NAMES[n + 1]}": swapped(n) for n in range(6)} | {f"no check for {n}": without(n) for n in NAMES}
faults |= {"four reasons under two names": Merged, "a refused frame uses up its sender": Blocks}
missed = 0
for name, cls in faults.items():
    hit = failed(cls); missed += not hit
    print("caught" if hit else "MISSED", name, f"({len(hit)} vectors)")
print(len(faults), "planted faults,", missed, "missed. The missed swap changes nothing: a sender already seen is always a neighbour, so no frame can fail both checks.")
sys.exit(bool(bad) or missed != 1)
