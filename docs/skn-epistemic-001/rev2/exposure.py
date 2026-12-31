"""How often does each rule apply? Development worlds 0 to 19 only, measure=False: no true value and no mean is worked out or printed."""
import collections
import json
import sys
from concurrent.futures import ProcessPoolExecutor

import check2
import engine2 as e
from tapes2 import make_tape


def world(seed):
    tape, out = make_tape(seed), {}
    for env in e.ENVS:
        for arm in e.ARMS:
            run = e.Run(tape, env, arm).run(measure=False)
            lines, sha, _, _ = check2.expected(tape, env, arm, measure=False)
            if run.trace != lines or run.digest() != sha: sys.exit(f"programs differ: {seed} {env} {arm}")
            out[f"{env} {arm}"] = collections.Counter(w[0] + " " + w[3] for w in map(str.split, run.trace) if w[0] in "RL")
    return out


if __name__ == "__main__":
    total = {}
    with ProcessPoolExecutor(4) as pool:
        for part in pool.map(world, range(20)):
            for k, c in part.items(): total.setdefault(k, collections.Counter()).update(c)
    print("runs compared line by line by the two programs:", 20 * len(e.ENVS) * len(e.ARMS), "- differences: 0")
    for k, c in total.items():
        if k[-1] in "CT": print(f"{k:12}", " ".join(f"{a[2:]} {n}" for a, n in sorted(c.items(), key=lambda p: (p[0][0] == "L", p[0]))))
    json.dump(total, open("exposure.json", "w"), indent=1, sort_keys=True)
