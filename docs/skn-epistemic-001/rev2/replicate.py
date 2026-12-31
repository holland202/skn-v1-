"""ChatGPT's own engine and its own two measures (independent/) on worlds 0 to 199, all worlds and arms.   python3 replicate.py --signature HEX --stage DIR [--workers 4]
independent/endpoints.py has to offer results(tape, world, arm) -> (SHA-256 of the trace, FIRST, TEAM). It shares only the inputs (tapes2.py) with the other two programs."""
import argparse
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import engine2 as e
import final
import gate
import tapes2

FIRST_WORLDS = 200


def job(a):
    if (own := str(gate.HERE / "independent")) not in sys.path: sys.path.insert(0, own)
    import endpoints
    j, seed = a; tape = tapes2.make_tape(seed); row = {"world": j, "seed": seed, "tape": tape.digest()}
    for env in final.envs(j):
        for arm in e.ARMS: sha, first, team = endpoints.results(tape, env, arm); row[f"{env} {arm}"] = [sha, float(first).hex(), float(team).hex()]
    return row


def head(panel): return dict(panel, by="independent")


def main(argv=None):
    p = argparse.ArgumentParser(); p.add_argument("--signature", required=True); p.add_argument("--stage", required=True); p.add_argument("--workers", type=int, default=4); a = p.parse_args(argv)
    try: top = head(final.panel(a.signature)); wanted = list(enumerate(final.seeds(top["randomness"])))[:FIRST_WORLDS]
    except ValueError as why: final.stop(why)
    f = Path(a.stage) / "independent.sealed"
    if f.exists(): final.stop("the independent run is there already")
    with ProcessPoolExecutor(a.workers) as pool: rows = list(pool.map(job, wanted))
    final.check_rows(rows, wanted); f.write_bytes(final.seal(top, rows)); print(f"{len(rows)} worlds repeated with the independent engine. Nothing has been compared or shown.")


if __name__ == "__main__": main()
