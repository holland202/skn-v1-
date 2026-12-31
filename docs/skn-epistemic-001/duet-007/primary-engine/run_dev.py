"""Development run: seeds 0 to 19 only, all six arms. There is no confirmation mode, and any other seed is refused before a tape is drawn."""
import argparse
import dataclasses
import hashlib
import json
import os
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


def make_row(seed, arm, tape, cfg, saved, value):
    """One ledger row from ONE saved copy of the run. Nothing is read from the engine again, so nothing can change after the check."""
    num = float.fromhex
    slot_of = {i: i for i in range(cfg.m)} | {ev["inst"]: ev["slot"] for ev in saved["events"]}
    chosen = [ev for ev in saved["events"] if ev["best"] is not None]
    truth = lambda pick: [num(ev["best_true"]) for ev in chosen if pick(ev["decision"])]
    row = dict(seed=seed, arm=arm, f_bar=value, audit_ok=False, tape=saved["tape"], trace=saved["trace_sha"], tx=saved["tx"], shifts=len(tape.shifts))
    row["decisions"] = {d: sum(ev["decision"] == d for ev in saved["events"]) for d in {ev["decision"] for ev in saved["events"]}}
    row["chosen_glitched"] = sum(tape.u_glitch[ev["best"][2] - 1][slot_of[ev["best"][4]]] < cfg.p_glitch for ev in chosen)
    row["chosen"] = len(chosen)
    row["chosen_error"] = [num(ev["best"][1]) - num(ev["best_true"]) for ev in chosen]
    row["chosen_true"] = truth(lambda d: True)
    row["refused_true"] = truth(lambda d: d == "REFUSE_RESIDUAL")
    row["allowed_true"] = truth(lambda d: d == "ALLOW")
    q = [0, 0, 0, 0]
    for ev in saved["events"]:
        for c, f in zip(ev["offers"], ev["f_true"]):
            q[(ev["t"] - c[2] > cfg.tau_age) + 2 * (abs(num(c[1]) - num(f)) > ACC)] += 1
    row["quadrants"] = q                          # fresh+accurate, old+accurate, fresh+inaccurate, old+inaccurate
    row["step_means"] = [num(v) / cfg.m for v in saved["step_sums"]]
    land, step, inflated, cells = sp.Landscape(tape, cfg), 1, 0, 0
    for ln in saved["trace"]:
        p = ln.split()
        if p[0] != "S": continue
        if int(p[1]) != step:
            step = int(p[1]); land.shift(step)
        if step > cfg.burn_in and p[5] != "-":
            cells += 1; inflated += num(p[5]) - land.value(int(p[4])) > ACC
    row["inflated_share"] = inflated / cells
    return row


def settings(p_glitch):
    """The run's settings and what is wrong with them. The checker has its own copy of Revision 1."""
    cfg = REV1 if p_glitch is None else dataclasses.replace(REV1, p_glitch=p_glitch)
    pinned = skn_audit.REVISION_1 | ({} if p_glitch is None else {"p_glitch": p_glitch})
    return cfg, skn_audit.settings_text(pinned)


def checked(job):
    """Returns the row and the checksum that its line in the ledger has to have. That checksum comes from the second program alone."""
    seed, arm, p_glitch = job
    cfg, pinned = settings(p_glitch)
    tape = make_tape(seed, cfg).frozen()          # engine, checker and row use the same inputs, which nobody can change
    seen = []
    e = sp.Engine(tape, arm, cfg, observer=lambda t, i, sent, arrived: seen.extend((t, i, f) for f in sent))
    try:
        e.run()
        saved, value = json.loads(json.dumps(e.state_dict())), e.f_bar()       # the only look at the finished engine
    except sp.HarnessError as err:               # rule R9: a void run stays in the ledger, with its reason and without a result
        return dict(seed=seed, arm=arm, audit_ok=False, void=e.failure or str(err), tape=tape.digest()), None
    want = skn_audit.expected_trace(tape, arm, cfg)
    meta, goal = want[1], skn_audit.expected_row(seed, tape, arm, cfg, want)
    row = make_row(seed, arm, tape, cfg, saved, value)
    row["audit_ok"] = True
    wrong = skn_audit.wrong_fields(saved, meta["record"]) + ["row " + k for k in skn_audit.wrong_fields(row, goal)]
    wrong += ["wire"] * (seen != meta["wire"]) + ["queries"] * (meta["queries"] != cfg.horizon * cfg.m or meta["max_reads"] != 1)
    wrong += ["settings"] * (saved.get("config") != pinned)
    if wrong:
        row.update(audit_ok=False, wrong=wrong)
    return row, skn_audit.line_sha(goal)


def one(job):
    return checked(job)[0]


def about(path, seeds, p_glitch):
    """What a reader of the ledger needs to know and the rows do not say: settings, programs, checksum."""
    here = os.path.dirname(os.path.abspath(__file__))
    sha = lambda f: hashlib.sha256(open(f, "rb").read()).hexdigest()
    return dict(ledger=os.path.basename(path), ledger_sha256=sha(path), seeds=seeds, arms=list(sp.ARMS), settings=settings(p_glitch)[1], status="DEV_ONLY, exploratory",
                programs={f: sha(os.path.join(here, f)) for f in ("run_dev.py", "skn_audit.py", "skn_primary.py", "skn_tapes.py")})


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, nargs="+", default=list(DEV_SEEDS))
    ap.add_argument("--p-glitch", type=float, default=None, help="diagnostic only; leave out for Revision 1")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    guard(a.seeds)
    jobs = [(s, arm, a.p_glitch) for s in a.seeds for arm in sp.ARMS]
    with Pool() as pool:
        done = pool.map(checked, jobs, chunksize=2)
    rows = [row for row, _ in done]
    sp.write_ledger(a.out, rows)
    wrong = skn_audit.check_file(a.out, [(s, arm, sha) for (s, arm, _), (_, sha) in zip(jobs, done)])
    with open(a.out + ".about.json", "w") as fh:
        json.dump(about(a.out, a.seeds, a.p_glitch), fh, indent=1)
    for w in wrong[:5] + [f"and {len(wrong) - 5} more"] * (len(wrong) > 5):
        print("LEDGER_WRONG", w)
    print(f"{len(rows)} runs, audit agreed on {sum(r['audit_ok'] for r in rows)}, file read back: {'ok' if not wrong else 'WRONG'}, ledger sha256 {hashlib.sha256(open(a.out, 'rb').read()).hexdigest()}")
    return 0 if all(r["audit_ok"] for r in rows) and not wrong else 1


if __name__ == "__main__":
    sys.exit(main())
