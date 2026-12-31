"""Opens the packed results, once and only as a whole.   python3 release.py --signature HEX --stage DIR --out RESULTS.jsonl [--workers 4]
Checked first: approval, lock, signature; every packed file belongs to this panel; no file too many or missing; every world, seed, arm and number; every world's inputs made again; one world of every
packed file run again with both programs; worlds 0 to 199 against the independent engine, trace and both measures. Only then is anything written, and never over an existing file."""
import argparse
import hashlib
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import final
import replicate
import tapes2


def tape(a): return tapes2.make_tape(a[1]).digest()


def again(randomness, name, wanted):
    """Which world of a packed file is run again: fixed by the public random number."""
    return wanted[int.from_bytes(hashlib.sha256(f"{final.SPAN}AGAIN|{randomness}|{name}".encode()).digest()[:8], "big") % len(wanted)]


def open_all(signature, stage, workers=4):
    head = final.panel(signature); parts = final.chunks(head["randomness"]); stage = Path(stage)
    if {f.name for f in stage.iterdir()} != {name for name, _ in parts} | {"independent.sealed"}: raise ValueError("the folder does not hold exactly the packed files of this panel")
    rows = []
    for name, wanted in parts: rows += final.unseal((stage / name).read_bytes(), head, wanted)
    wanted = [w for _, part in parts for w in part]; final.check_rows(rows, wanted)
    other = final.unseal((stage / "independent.sealed").read_bytes(), replicate.head(head), wanted[: replicate.FIRST_WORLDS])
    if other != rows[: replicate.FIRST_WORLDS]: raise ValueError("the independent engine disagrees")
    with ProcessPoolExecutor(workers) as pool:
        if [r["tape"] for r in rows] != list(pool.map(tape, wanted, chunksize=20)): raise ValueError("the inputs of a world are not the ones its seed gives")
        sample = [again(head["randomness"], name, part) for name, part in parts]
        if [rows[j] for j, _ in sample] != list(pool.map(final.job, sample)): raise ValueError("a world run again gives something else")
    return head, rows


def main(argv=None):
    p = argparse.ArgumentParser(); p.add_argument("--signature", required=True); p.add_argument("--stage", required=True); p.add_argument("--out", required=True); p.add_argument("--workers", type=int, default=4); a = p.parse_args(argv)
    try: head, rows = open_all(a.signature, a.stage, a.workers)
    except (ValueError, OSError, RuntimeError, KeyError, TypeError) as why: final.stop(f"nothing is released: {why}")
    body = "".join(json.dumps(r, sort_keys=True) + "\n" for r in rows)
    try:
        with open(a.out, "x", encoding="utf8") as out: out.write(json.dumps(dict(head, body=hashlib.sha256(body.encode()).hexdigest()), sort_keys=True) + "\n" + body)
    except FileExistsError: final.stop("this file exists already")
    print(f"RELEASED: {len(rows)} worlds, every check passed. Now everybody opens their forecast, then: python3 report.py --in {a.out}")


if __name__ == "__main__": main()
