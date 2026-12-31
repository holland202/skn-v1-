"""For a comparison of the two measures that shows no mean: per constructed run the SHA-256 of 'FIRST TEAM', both as float.hex(), one blank between. Writes ENDPOINT_DIGESTS.json.
Another program:  python3 endpoint_digests.py --check FOLDER, where FOLDER/endpoints.py offers results(tape, world, arm) -> (trace SHA-256, FIRST, TEAM)."""
import hashlib, json, sys
from concurrent.futures import ProcessPoolExecutor

import engine2 as e
import test_rev2 as t

own = lambda tape, env, arm: (lambda r: (r.digest(), r.newcomer_mean(), r.team_mean()))(e.Run(tape, env, arm).run())
JOBS = [(w, env, arm) for w in t.WORLDS for env in ("FAULTY", "CHANGING", "BOTH", "RATE12") for arm in e.ARMS]


def one(job):
    name, env, arm = job; results = own
    if "--check" in sys.argv:
        if sys.argv[-1] not in sys.path: sys.path.insert(0, sys.argv[-1])
        import endpoints; results = endpoints.results
    sha, first, team = results(t.world(name), env, arm); return f"{name} | {env} | {arm}", [sha, hashlib.sha256(f"{float(first).hex()} {float(team).hex()}".encode()).hexdigest()]


if __name__ == "__main__":
    with ProcessPoolExecutor(4) as pool: got = dict(pool.map(one, JOBS, chunksize=10))
    if "--check" in sys.argv:
        want = json.load(open("ENDPOINT_DIGESTS.json")); wrong = [k for k in want if got.get(k) != want[k]]; print(f"{len(want) - len(wrong)} of {len(want)} runs agree in trace and both measures", wrong[:4]); sys.exit(bool(wrong))
    json.dump(got, open("ENDPOINT_DIGESTS.json", "w"), indent=0); print(len(got), "runs", len({v[1] for v in got.values()}), "different pairs of measures")
