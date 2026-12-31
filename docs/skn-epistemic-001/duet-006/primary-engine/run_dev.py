"""Development run: seeds 0 to 19 only, all six arms. There is no confirmation mode, and any other seed is refused before a tape is drawn."""
import argparse
import dataclasses
import hashlib
import json
import math
import sys
from multiprocessing import Pool

import skn_audit
import skn_primary as sp
from skn_tapes import REV1, make_tape

DEV_SEEDS = tuple(range(20))
ACC = 0.04


def guard(seeds):
    if any(type(s) is not int or s not in DEV_SEEDS for s in seeds) or len(set(seeds)) != len(seeds):
        raise SystemExit("CONFIRMATION_ON_HOLD: only development seeds 0 to 19, each once")


def one(job):
    seed, arm, p_glitch = job
    cfg = REV1 if p_glitch is None else dataclasses.replace(REV1, p_glitch=p_glitch)
    tape = make_tape(seed, cfg)
    seen = []
    e = sp.Engine(tape, arm, cfg, observer=lambda t, i, sent, arrived: seen.extend((t, i, f) for f in sent))
    try:
        e.run()
    except sp.HarnessError as err:               # rule R9: a void run stays in the ledger, with its reason and without a result
        return dict(seed=seed, arm=arm, audit_ok=False, void=e.failure or str(err), tape=tape.digest())
    want, meta = skn_audit.expected_trace(tape, arm, cfg)
    ok = (not skn_audit.wrong_fields(e.state_dict(), meta["record"]) and seen == meta["wire"] and meta["f_bar"] == e.f_bar() and meta["bytes"] == e.tx_bytes == e.rx_bytes
          and set(e.sensor.calls.values()) == {1} and e.queries() == meta["queries"] == 3200)
    slot_of = {i: i for i in range(cfg.m)} | {ev["inst"]: ev["slot"] for ev in e.events}
    glitched = lambda c: tape.u_glitch[c.t_meas - 1][slot_of[c.orig]] < cfg.p_glitch
    row = dict(seed=seed, arm=arm, f_bar=e.f_bar(), audit_ok=ok, tape=tape.digest(), trace=e.trace_digest(), tx=e.tx_bytes, shifts=len(tape.shifts))
    chosen = [ev for ev in e.events if ev["best"] is not None]
    row["decisions"] = {d: sum(ev["decision"] == d for ev in e.events) for d in {ev["decision"] for ev in e.events}}
    row["chosen_glitched"] = sum(glitched(ev["best"]) for ev in chosen)
    row["chosen"] = len(chosen)
    row["chosen_error"] = [ev["best"].f_hat - ev["best_true"] for ev in chosen]
    row["chosen_true"] = [ev["best_true"] for ev in chosen]
    row["refused_true"] = [ev["best_true"] for ev in chosen if ev["decision"] == "REFUSE_RESIDUAL"]
    row["allowed_true"] = [ev["best_true"] for ev in chosen if ev["decision"] == "ALLOW"]
    q = [0, 0, 0, 0]
    for ev in e.events:
        for c, truth in zip(ev["offers"], ev["f_true"]):
            q[(ev["t"] - c.t_meas > cfg.tau_age) + 2 * (abs(c.f_hat - truth) > ACC)] += 1
    row["quadrants"] = q                          # fresh+accurate, old+accurate, fresh+inaccurate, old+inaccurate
    row["step_means"] = [v / cfg.m for v in e.step_sums]
    w, inflated, cells = skn_audit.World(tape, cfg), 0, 0
    for ln in want:
        p = ln.split()
        if p[0] != "S": continue
        t, i = int(p[1]), int(p[2])
        if i == 0: w.advance(t)
        if t > cfg.burn_in and p[5] != "-":
            cells += 1; inflated += float.fromhex(p[5]) - w.truth(int(p[4])) > ACC
    row["inflated_share"] = inflated / cells
    return row


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, nargs="+", default=list(DEV_SEEDS))
    ap.add_argument("--p-glitch", type=float, default=None, help="diagnostic only; leave out for Revision 1")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    guard(a.seeds)
    with Pool() as pool:
        rows = pool.map(one, [(s, arm, a.p_glitch) for s in a.seeds for arm in sp.ARMS], chunksize=2)
    sp.write_ledger(a.out, rows)
    print(f"{len(rows)} runs, audit agreed on {sum(r['audit_ok'] for r in rows)}, ledger sha256 {hashlib.sha256(open(a.out, 'rb').read()).hexdigest()}")
    return 0 if all(r["audit_ok"] for r in rows) else 1


if __name__ == "__main__":
    sys.exit(main())
