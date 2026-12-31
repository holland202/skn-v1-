"""Compares both engines line by line on development seeds 0 to 19, with and without glitches. Usage: compare_engines.py PRIMARY_DIR REFERENCE_DIR TAPES_DIR"""
import dataclasses, gzip, sys
from multiprocessing import Pool
from pathlib import Path
sys.path[:0] = sys.argv[1:3]
import skn_primary as sp, skn_ref_pure as ref
from skn_tapes import REV1, make_tape


def one(seed):
    mine, raw, out = make_tape(seed), gzip.decompress((Path(sys.argv[3]) / f"dev-seed-{seed:02}.txt.gz").read_bytes()), []
    theirs = ref.parse_tape(raw)
    assert "\n".join(mine.lines()) + "\n" == raw.decode()
    for name, cfg, tape in (("as planned", REV1, theirs), ("no glitches", dataclasses.replace(REV1, p_glitch=0.0), dataclasses.replace(theirs, glitch={t: (0.5,) * 16 for t in range(1, 201)}))):
        for arm in sp.ARMS:
            e = sp.Engine(mine, arm, cfg).run(); trace, s = ref.run(tape, int(arm[1]))
            a, b = e.trace, trace.decode().splitlines()
            first = next((n for n, (x, y) in enumerate(zip(a, b)) if x != y), None if len(a) == len(b) else min(len(a), len(b)))
            out.append((name, seed, arm, first is None, e.f_bar() == s["mean_fitness"], e.tx_bytes == s["tx_bytes"], len(a), first))
    return out


if __name__ == "__main__":
    with Pool() as pool: rows = [r for part in pool.map(one, range(20)) for r in part]
    for name in ("as planned", "no glitches"):
        q = [r for r in rows if r[0] == name]
        print(f"{name}: {len(q)} runs, trace equal {sum(r[3] for r in q)}, fitness equal {sum(r[4] for r in q)}, bytes equal {sum(r[5] for r in q)}, lines {sum(r[6] for r in q)}")
    for r in rows:
        if not (r[3] and r[4] and r[5]): print("DIFFERS", r)
