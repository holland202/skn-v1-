"""Opens the packed results, once and only as a whole.   python3 release.py --signature HEX --stage DIR --out RESULTS.jsonl [--workers 4]
Checked first: approval, lock, signature; every packed file belongs to this panel; no file too many or missing; every world, seed, arm and number; worlds 0 to 199 against the independent engine, trace and
both measures; and every single world made and run again from its seed. Only then is anything written, and never over an existing file."""
import argparse
import hashlib
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import engine2 as e
import final
import replicate
import tapes2


def again(a):
    """One world from its seed, by the first program alone. The numbers hang on the public random number and the approved programs and on nothing else, so a changed number cannot survive this."""
    j, seed = a; tape = tapes2.make_tape(seed); row = {"world": j, "seed": seed, "tape": tape.digest()}
    for env in final.envs(j):
        for arm in e.ARMS: r = e.Run(tape, env, arm).run(); row[f"{env} {arm}"] = [r.digest(), r.newcomer_mean().hex(), r.team_mean().hex()]
    return row


def replay(rows, wanted, workers):
    """Every world again. ValueError names the first one that differs."""
    with ProcessPoolExecutor(workers) as pool:
        for mine, row in zip(pool.map(again, wanted, chunksize=5), rows, strict=True):
            if mine != row: raise ValueError(f"world {mine['world']} run again gives something else")
            if row["world"] % 500 == 499: print(f"worlds up to {row['world']} run again, no difference", flush=True)


def open_all(signature, stage, workers=4):
    head = final.panel(signature); parts = final.chunks(head["randomness"]); stage = Path(stage)
    if {f.name for f in stage.iterdir()} != {name for name, _ in parts} | {"independent.sealed"}: raise ValueError("the folder does not hold exactly the packed files of this panel")
    rows = []
    for name, wanted in parts: rows += final.unseal((stage / name).read_bytes(), head, wanted)
    wanted = [w for _, part in parts for w in part]; final.check_rows(rows, wanted)
    other = final.unseal((stage / "independent.sealed").read_bytes(), replicate.head(head), wanted[: replicate.FIRST_WORLDS])
    if other != rows[: replicate.FIRST_WORLDS]: raise ValueError("the independent engine disagrees")
    replay(rows, wanted, workers); return head, rows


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
