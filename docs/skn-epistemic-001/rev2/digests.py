"""The digests of 560 runs on constructed worlds, for the comparison with another engine."""
import json, test_rev2 as t, engine2 as e
from concurrent.futures import ProcessPoolExecutor
def one(j): name, env, arm = j; return f"{name} | {env} | {arm}", e.Run(t.world(name), env, arm).run(measure=False).digest()
if __name__ == "__main__":
    jobs = [(w, env, arm) for w in t.WORLDS for env in ("FAULTY", "CHANGING", "BOTH", "RATE12") for arm in e.ARMS]
    with ProcessPoolExecutor(4) as p: out = dict(p.map(one, jobs, chunksize=10))
    json.dump({"tapes": {w: t.world(w).digest() for w in t.WORLDS} | {"seed 1": t.tapes2.make_tape(1).digest(), "seed 2": t.tapes2.make_tape(2).digest()}, "runs": out}, open("DIGESTS.json", "w"), indent=0)
    print(len(out), "runs,", len(set(out.values())), "different digests")
