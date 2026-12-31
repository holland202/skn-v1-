"""The final run of Revision 2.   python3 final.py --pulse PULSE.json --out DIR [--workers 4]
Refuses to start unless PLAN-REV2.md in this folder says that Chad Holland approved it and its SHA-256 and those of the three forecasts are the ones in LOCK.json.
Every run is made by engine2.py and rebuilt by check2.py. One difference in any line stops everything. No result is printed before all worlds are finished. An interrupted run goes on where it stopped."""
import argparse
import hashlib
import json
import re
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import check2
import engine2 as e
import tapes2

WORLDS, CURVE_WORLDS, CHUNK = 4000, 1000, 50
MAIN, CURVE = ("FAULTY", "CHANGING", "BOTH"), ("RATE00", "RATE01", "RATE06", "RATE12")
HERE = Path(__file__).resolve().parent
sha = lambda path: hashlib.sha256(Path(path).read_bytes()).hexdigest()


def stop(why): sys.exit("STOPPED: " + why)


def seeds(randomness, n=WORLDS):
    """World j gets the first 8 bytes of SHA-256('SKN-EPISTEMIC-001 R2|' + randomness + '|' + j) as a whole number."""
    s = [int.from_bytes(hashlib.sha256(f"SKN-EPISTEMIC-001 R2|{randomness}|{j}".encode()).digest()[:8], "big") for j in range(n)]
    if len(set(s)) != n or min(s) < 10 ** 12: stop("a seed twice, or one small enough to have been used before")
    return s


def pulse(path, lock):
    p = json.loads(Path(path).read_text())
    if p["round"] != lock["round"]: stop("not the round fixed in LOCK.json")
    if not re.fullmatch("[0-9a-f]{64}", p["randomness"]) or hashlib.sha256(bytes.fromhex(p["signature"])).hexdigest() != p["randomness"]: stop("the pulse does not fit its own signature")
    return p["randomness"]


def world(tape, envs, arms=e.ARMS):
    row = {"tape": tape.digest()}
    for env in envs:
        for arm in arms:
            r = e.Run(tape, env, arm).run(); lines, digest, first, team = check2.expected(tape, env, arm); got = (r.digest(), r.newcomer_mean(), r.team_mean())
            if r.trace != lines or got != (digest, first, team): raise RuntimeError(f"the two programs differ: world {tape.name} {env} {arm}")
            row[f"{env} {arm}"] = [got[0], got[1].hex(), got[2].hex()]
    return row


def job(a):
    j, seed = a; return {"world": j, "seed": seed, **world(tapes2.make_tape(seed), MAIN + (CURVE if j < CURVE_WORLDS else ()))}


def main():
    p = argparse.ArgumentParser(); p.add_argument("--pulse", required=True); p.add_argument("--out", required=True); p.add_argument("--workers", type=int, default=4); a = p.parse_args()
    lock = json.loads((HERE / "LOCK.json").read_text()); plan = HERE / "PLAN-REV2.md"
    if not re.search(r"^\*\*Status: APPROVED by Chad Holland on \d{4}-\d\d-\d\d", plan.read_text(encoding="utf8"), re.M): stop("the plan is not approved")
    for name, want in lock["files"].items():
        if sha(HERE / name) != want: stop(f"{name} is not the locked file")
    if set(lock["files"]) < {"PLAN-REV2.md", "engine2.py", "check2.py", "tapes2.py", "contrasts.py", "interval2.py", "report.py", "final.py", "forecasts/claude.json", "forecasts/chatgpt.json", "forecasts/gemini.json"}: stop("LOCK.json is incomplete")
    todo = list(enumerate(seeds(pulse(a.pulse, lock), WORLDS))); out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(a.workers) as pool:
        for k in range(0, WORLDS, CHUNK):
            f = out / f"worlds_{k:04d}.jsonl"
            if f.exists(): continue
            text = "".join(json.dumps(r, sort_keys=True) + "\n" for r in pool.map(job, todo[k:k + CHUNK])); t = f.with_suffix(".part"); t.write_text(text); t.rename(f)
            if k % 500 == 0: print(f"worlds {k} to {k + CHUNK - 1} finished, both programs agree", flush=True)
    print("ALL WORLDS FINISHED. Now: python3 report.py --in", a.out)


if __name__ == "__main__": main()
