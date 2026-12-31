"""The final run of Revision 2.   python3 final.py --signature HEX --stage DIR [--workers 4]
HEX is the drand signature of the round that follows from the lock (python3 final.py --round prints its number). Without approval, lock and a genuine signature no world is made.
Every run is made by engine2.py and rebuilt by check2.py; one difference in any line stops everything. The results go into a closed folder in a packed form that nobody reads by accident.
Whoever runs this could unpack them. The plan forbids it, no program can. release.py opens them, once, when the panel is complete."""
import argparse
import hashlib
import json
import math
import re
import sys
import zlib
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import beacon
import check2
import engine2 as e
import gate
import tapes2

WORLDS, CURVE_WORLDS, CHUNK = 4000, 1000, 50
MAIN, CURVE = ("FAULTY", "CHANGING", "BOTH"), ("RATE00", "RATE01", "RATE06", "RATE12")
SPAN = "SKN-EPISTEMIC-001 R2|"


def stop(why): sys.exit(f"STOPPED: {why}")


def envs(j): return MAIN + (CURVE if j < CURVE_WORLDS else ())


def seeds(randomness, n=None):
    """World j = 0, 1, 2, ... gets the first 8 bytes (big-endian) of SHA-256('SKN-EPISTEMIC-001 R2|' + randomness + '|' + j), j written in decimal."""
    s = [int.from_bytes(hashlib.sha256(f"{SPAN}{randomness}|{j}".encode()).digest()[:8], "big") for j in range(n or WORLDS)]
    if len(set(s)) != len(s) or min(s) < 10 ** 12: raise ValueError("a seed twice, or one small enough to have been used before")
    return s


def panel(signature):
    """Everything the worlds hang on. ValueError if one link is missing."""
    approved = gate.approval(); commit, time = gate.lock(); number = beacon.round_after(time)
    return dict(approval=approved, lock=commit, lock_time=time, chain=beacon.CHAIN, round=number, signature=signature, randomness=beacon.randomness(number, signature), worlds=WORLDS, curve_worlds=CURVE_WORLDS, chunk=CHUNK)


def world(j, seed):
    tape = tapes2.make_tape(seed); row = {"world": j, "seed": seed, "tape": tape.digest()}
    for env in envs(j):
        for arm in e.ARMS:
            r = e.Run(tape, env, arm).run(); lines, digest, first, team = check2.expected(tape, env, arm); got = (r.digest(), r.newcomer_mean(), r.team_mean())
            if r.trace != lines or got != (digest, first, team): raise RuntimeError(f"the two programs differ: world {j} {env} {arm}")
            row[f"{env} {arm}"] = [got[0], got[1].hex(), got[2].hex()]
    return row


def job(a): return world(*a)


def check_rows(rows, wanted):
    """rows are exactly the worlds in `wanted` ([(number, seed), ...]), in order, each with exactly its arms and with possible numbers only."""
    if [(r.get("world"), r.get("seed")) for r in rows] != list(wanted) or any(type(r["world"]) is not int or type(r["seed"]) is not int for r in rows): raise ValueError("worlds or seeds missing, twice, strange or out of order")
    for r in rows:
        cells = {f"{env} {arm}" for env in envs(r["world"]) for arm in e.ARMS}
        if set(r) != {"world", "seed", "tape"} | cells: raise ValueError(f"world {r['world']}: arms missing or too many")
        for name in cells:
            sha, *numbers = r[name]
            if not re.fullmatch("[0-9a-f]{64}", sha) or len(numbers) != 2: raise ValueError(f"world {r['world']} {name}: wrong form")
            for text in numbers:
                v = float.fromhex(text)
                if not math.isfinite(v) or not 0 <= v <= 1 or v.hex() != text: raise ValueError(f"world {r['world']} {name}: an impossible mean")


def seal(head, rows):
    body = "".join(json.dumps(r, sort_keys=True) + "\n" for r in rows).encode()
    return zlib.compress(json.dumps(dict(head, body=hashlib.sha256(body).hexdigest()), sort_keys=True).encode() + b"\n" + body)


def unseal(raw, head, wanted):
    """The rows of one packed file, if it belongs to this panel and holds exactly these worlds. ValueError otherwise."""
    try: top, body = zlib.decompress(raw).split(b"\n", 1)
    except (zlib.error, ValueError): raise ValueError("a packed file is damaged") from None
    if json.loads(top, object_pairs_hook=gate.unique) != dict(head, body=hashlib.sha256(body).hexdigest()): raise ValueError("a packed file belongs to another panel or was changed")
    rows = [json.loads(line, object_pairs_hook=gate.unique) for line in body.decode().splitlines()]
    check_rows(rows, wanted); return rows


def chunks(randomness):
    todo = list(enumerate(seeds(randomness)))
    return [(f"worlds_{k:04d}.sealed", todo[k:k + CHUNK]) for k in range(0, WORLDS, CHUNK)]


def main(argv=None):
    p = argparse.ArgumentParser(); p.add_argument("--round", action="store_true"); p.add_argument("--signature"); p.add_argument("--stage"); p.add_argument("--workers", type=int, default=4); a = p.parse_args(argv)
    try:
        if a.round:
            gate.approval(); n = beacon.round_after(gate.lock()[1]); print(n, "published at", beacon.published(n), "UTC seconds"); return
        if not a.signature or not a.stage: stop("--signature and --stage are needed")
        head = panel(a.signature); parts = chunks(head["randomness"])
    except ValueError as why: stop(why)
    stage = Path(a.stage); stage.mkdir(parents=True, exist_ok=True, mode=0o700); stage.chmod(0o700)
    with ProcessPoolExecutor(a.workers) as pool:
        for name, wanted in parts:
            f = stage / name
            if f.exists():                                                     # an interrupted run: what is there has to be this panel's, or nothing goes on
                try: unseal(f.read_bytes(), head, wanted)
                except ValueError as why: stop(f"{name}: {why}")
                continue
            rows = list(pool.map(job, wanted)); check_rows(rows, wanted)
            t = f.with_suffix(".part"); t.write_bytes(seal(head, rows)); t.rename(f)
            if wanted[0][0] % 500 == 0: print(f"worlds {wanted[0][0]} to {wanted[-1][0]} finished, both programs agree", flush=True)
    print("ALL WORLDS FINISHED. Nothing has been shown. Next: replicate.py, then release.py")


if __name__ == "__main__": main()
