"""Written after the development results were seen. Descriptive, no prediction attached."""
import math
import sys
from multiprocessing import Pool

import skn_primary as sp
from skn_tapes import REV1, make_tape


def one(job):
    seed, arm = job
    e = sp.Engine(make_tape(seed), arm).run()
    out = dict(arm=arm, n=0, any_ok=0, best_ok=0, q=[0] * 4, top=[], pick=[], ages=[])
    for ev in e.events:
        ok = [abs(c.f_hat - f) <= 0.04 for c, f in zip(ev["offers"], ev["f_true"])]
        out["n"] += 1; out["any_ok"] += any(ok)
        out["best_ok"] += ok[ev["offers"].index(ev["best"])] if ev["best"] else 0
        out["top"].append(max(ev["f_true"])); out["pick"].append(ev["best_true"] if ev["best"] else float("nan"))
        for c, good in zip(ev["offers"], ok): out["q"][(ev["t"] - c.t_meas > 15) + 2 * (not good)] += 1
    return out


if __name__ == "__main__":
    with Pool() as p: rows = p.map(one, [(s, a) for s in range(20) for a in sp.ARMS[1:]])
    m = lambda v: math.fsum(v) / len(v)
    for a in sp.ARMS[1:]:
        r = [x for x in rows if x["arm"] == a]; n = sum(x["n"] for x in r); q = [sum(x["q"][i] for x in r) for i in range(4)]
        top, pick = [v for x in r for v in x["top"]], [v for x in r for v in x["pick"] if v == v]
        print(a, f"replacements {n}  at least one accurate offer {sum(x['any_ok'] for x in r) / n:.3f}  chosen offer accurate {sum(x['best_ok'] for x in r) / n:.3f}  "
              f"best true state on offer {m(top):.3f}  state chosen {m(pick):.3f}  quadrants " + " ".join(f"{v / sum(q):.3f}" for v in q))
