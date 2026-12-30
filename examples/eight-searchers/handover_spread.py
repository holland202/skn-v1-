"""How far do the six comparisons vary from map to map? Prints that, and nothing else.

A trial for choosing the number of maps in SWARM-KNOWLEDGE-003. It runs the five scored arms on maps that
were already used, so it is not a result: no mean, sign, estimate or single map is printed or kept.
Usage: python handover_spread.py --owner-said-yes      (it runs handover arms, so it waits for Chad Holland)
"""
import sys
from math import sqrt
from statistics import NormalDist, stdev
from handover_phase import packet_seed
from handover_runner import KNOWN_USED, make_world, require, run_fixture
from handover_score import NAMES, SCORED, contrasts

MAPS = tuple(range(0, 128)) + tuple(range(10000, 10128))
STUDY = "SWARM-KNOWLEDGE-003 spread trial"
PLANNED = 512                        # maps in the study, half of them per layout
MOST = {"P1": .5, "P3": .25}         # largest acceptable half width, in expected targets: half of each threshold


def one_map(seed):
    require(seed in KNOWN_USED, "only maps that were already used")
    return run_fixture(make_world(seed), tuple(packet_seed(STUDY, seed, i) for i in (0, 1)), SCORED)[0]


def spread(rows, planned=PLANNED):
    """Per comparison: standard deviation for the uniform and the clustered maps, and the half width to expect."""
    rows = list(rows)
    require(type(planned) is int and planned >= 4 and planned % 2 == 0, "planned count must be even and at least four")
    ids = [seed for seed, _ in rows]
    require(all(type(seed) is int for seed in ids) and len(ids) == len(MAPS)
            and set(ids) == set(MAPS), "exact pilot map set required")
    for _, row in rows:
        require(set(row) == set(SCORED), "exact scored arms required")
        require(all(type(row[a]["cells"]) is int and 0 <= row[a]["cells"] <= 640 for a in SCORED),
                "invalid coverage")
    z = NormalDist().inv_cdf(1 - .05 / (2 * len(NAMES)))
    out = {}
    for i, name in enumerate(NAMES):
        u, c = ([contrasts(row)[i] / 200 for s, row in rows if (s < 10000) == side] for side in (True, False))
        out[name] = (stdev(u), stdev(c), z * sqrt((stdev(u) ** 2 + stdev(c) ** 2) / (2 * planned)))
    return out


def enough(out):
    return all(out[name][2] <= most for name, most in MOST.items())


def report(out):
    lines = ["comparison      spread uniform  spread clustered  half width at %d maps" % PLANNED]
    lines += [f"{n:<15} {a:14.2f}  {b:16.2f}  {h:21.3f}" for n, (a, b, h) in out.items()]
    return "\n".join(lines + [f"{PLANNED} maps are {'enough' if enough(out) else 'NOT enough'} by the rule set beforehand: "
                              + ", ".join(f"{n} at most {m}" for n, m in MOST.items())])


if __name__ == "__main__":
    if sys.argv[1:] != ["--owner-said-yes"]:
        sys.exit("Not run: this runs handover arms and waits for Chad Holland's yes.")
    print(report(spread([(s, one_map(s)) for s in MAPS])))
