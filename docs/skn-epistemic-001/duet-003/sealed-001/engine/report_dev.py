"""Development report. Descriptive only: 20 development worlds give no registered verdict."""
import math
import sys

import skn_primary as sp
import skn_score as ss

m = lambda v: math.fsum(v) / len(v)
sd = lambda v: math.sqrt(math.fsum((x - m(v)) ** 2 for x in v) / (len(v) - 1))


def load(path):
    rows = sp.read_ledger(path)
    keys = [(r["seed"], r["arm"]) for r in rows]
    if len(set(keys)) != 120 or {s for s, _ in keys} != set(range(20)) or not all(r["audit_ok"] for r in rows):
        raise SystemExit("LEDGER_INCOMPLETE")
    return {k: r for k, r in zip(keys, rows)}


def main(path, diag):
    R, G = load(path), load(diag)
    seeds = range(20)
    F = lambda D, a: [D[(s, a)]["f_bar"] for s in seeds]
    diff = lambda D, a, b: [x - y for x, y in zip(F(D, a), F(D, b))]
    print("arm  mean F-bar  sd over worlds")
    for a in ss.ARMS: print(f"{a}   {m(F(R, a)):.4f}      {sd(F(R, a)):.4f}")
    inter = [p - q for p, q in zip(diff(R, "A4", "A3"), diff(R, "A2", "A1"))]
    t99 = ss.t_quantile(1199 / 1200, 99)
    print("\ncontrast        mean      sd       half-width expected at n = 100")
    con = {"A3-A1": diff(R, "A3", "A1"), "A3-A2": diff(R, "A3", "A2"), "A3-A5": diff(R, "A3", "A5"), "A4-A3": diff(R, "A4", "A3"), "A3-A0": diff(R, "A3", "A0"),
           "interaction": inter, "A5-A1": diff(R, "A5", "A1"), "A5-A0": diff(R, "A5", "A0")}
    for k, v in con.items(): print(f"{k:12s} {m(v):+.4f}   {sd(v):.4f}   {t99 * sd(v) / 10:.4f}   worlds above zero: {sum(x > 0 for x in v)} of 20")
    def gate(D):
        d = [D[(s, "A3")]["decisions"] for s in seeds]; r = sum(x.get("REFUSE_RESIDUAL", 0) for x in d); return r, r + sum(x.get("ALLOW", 0) for x in d)
    r, n = gate(R); rg, ng = gate(G)
    cg, c = sum(R[(s, "A3")]["chosen_glitched"] for s in seeds), sum(R[(s, "A3")]["chosen"] for s in seeds)
    q = [sum(R[(s, "A3")]["quadrants"][i] for s in seeds) for i in range(4)]; share = [x / sum(q) for x in q]
    pool = lambda D, a, k: [x for s in seeds for x in D[(s, a)][k]]
    print(f"\nA3 gate: refused {r} of {n} = {r / n:.3f}")
    print(f"A3 chosen claims from a glitched reading: {cg} of {c} = {cg / c:.3f}")
    print(f"A3 chosen claim minus truth: mean {m(pool(R, 'A3', 'chosen_error')):+.3f}")
    print(f"true value of refused states: mean {m(pool(R, 'A3', 'refused_true')):.3f}; below 0.500: {sum(x < 0.5 for x in pool(R, 'A3', 'refused_true'))} of {len(pool(R, 'A3', 'refused_true'))}")
    print(f"true value of allowed states: mean {m(pool(R, 'A3', 'allowed_true')):.3f}")
    print("A3 packets: fresh+accurate, old+accurate, fresh+inaccurate, old+inaccurate = " + ", ".join(f"{x:.3f}" for x in share))
    print("share of agent-steps after burn-in whose stored value is more than 0.04 too high: " + ", ".join(f"{a} {m([R[(s, a)]['inflated_share'] for s in seeds]):.3f}" for a in ss.ARMS))
    print(f"\ndiagnostic p_glitch = 0: A3 refused {rg} of {ng} = {rg / ng:.3f}")
    for a in ss.ARMS: print(f"  {a} {m(F(G, a)):.4f}", end="")
    print()
    for x, y in (("A3", "A0"), ("A3", "A5"), ("A3", "A1"), ("A5", "A0")): v = diff(G, x, y); print(f"  {x}-{y} {m(v):+.4f} sd {sd(v):.4f}")
    best = max(ss.ARMS, key=lambda a: m(F(R, a)))
    P = [("D1", r / n, r / n >= .80), ("D2", cg / c, cg / c >= .60), ("D3", m(con["A3-A0"]), -.005 < m(con["A3-A0"]) < .010), ("D4", -m(con["A3-A5"]), -m(con["A3-A5"]) >= .010),
         ("D5", m(con["A3-A1"]), m(con["A3-A1"]) < 0), ("D6", m(con["A3-A2"]), m(con["A3-A2"]) < 0), ("D7", m(con["A4-A3"]), abs(m(con["A4-A3"])) < .005),
         ("D8", m(inter), m(inter) > -.010), ("D9", best, best == "A5"), ("D10", m(con["A5-A1"]), m(con["A5-A1"]) > 0), ("D11", min(share), min(share) >= .05),
         ("D12", m(F(R, "A0")), .56 <= m(F(R, "A0")) <= .62), ("D13", rg / ng, rg / ng <= .65), ("D14", m(diff(G, "A3", "A0")), m(diff(G, "A3", "A0")) >= .010)]
    print("\npredictions")
    for k, v, good in P: print(f"{k:4s} {v if isinstance(v, str) else format(v, '+.4f')}  {'HELD' if good else 'REFUTED'}")
    print(f"{sum(g for *_, g in P)} of {len(P)} held")


if __name__ == "__main__":
    main(*sys.argv[1:3])
