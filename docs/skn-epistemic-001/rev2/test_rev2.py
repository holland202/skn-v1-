"""Tests of the Revision 2 programs on constructed worlds. No study seed, and no mean of true values is ever printed. python3 test_rev2.py"""
import math
import sys
from concurrent.futures import ProcessPoolExecutor

import check2
import engine2 as e
import fixtures2 as x
import tapes2


def world(name):
    kind, *label = name.split(); return x.edge(*map(float.fromhex, label)) if kind == "edge" else getattr(x, kind)(*label)


LIMIT = e.THETA.hex(), math.nextafter(e.THETA, 1).hex(), math.nextafter(e.THETA, 0).hex()
WORLDS = ["toy 1", "toy 2", "toy 3", "coarse 1", "coarse 2", "coarse 3", "border 0", "border 1", *(f"edge {v}" for v in LIMIT), *(f"edge 0x1p-1 {v}" for v in LIMIT)]


def compare(job):
    name, env, arm = job; tape = world(name); r = e.Run(tape, env, arm).run(); lines, sha, first, team = check2.expected(tape, env, arm)
    return r.trace == lines and r.digest() == sha and r.newcomer_mean() == first and r.team_mean() == team


def by_hand():
    """Cases worked out on paper."""
    words = lambda tape, arm: {w.split()[3] for w in e.Run(tape, "FAULTY", arm).run().trace if w[0] in "R"}
    assert words(x.edge(e.THETA), "HC") == {"MATCH"} and words(x.edge(math.nextafter(e.THETA, 1)), "HC") == {"MISMATCH"}       # exactly on the limit still fits
    looks = [w.split() for w in e.Run(x.edge(0.5), "FAULTY", "HC").run().trace if w[0] == "L"]
    assert len(looks) == 36 and {w[3] for w in looks} == {"CONFIRMED"}                                                      # 0 against a claim of 0: the second place is confirmed though its number is lower
    second = lambda later: {w.split()[3] for w in e.Run(x.edge(0.5, later), "FAULTY", "HC").run().trace if w[0] == "L"}
    assert second(e.THETA) == {"CONFIRMED"} and second(math.nextafter(e.THETA, 1)) == {"STAYED"}                            # the same limit for the second claim
    assert {w.split()[3] for w in e.Run(x.edge(0.5), "FAULTY", "HT").run().trace if w[0] == "L"} == {"STAYED"}               # looking twice keeps the higher own reading
    t = x.toy("1")
    for arm in e.ARMS:
        for env in e.ENVS:
            r = e.Run(t, env, arm).run(); assert r.reads == 3200 and len([w for w in r.trace if w[0] == "R"]) == 36 and len(r.places) == 200
    run = e.Run(t, "FAULTY", "HA"); snap = [e.Agent(i, i, v, 1) for i, v in enumerate([.1, .9, .3, .9, .5, .2] + [0.0] * 10)]
    offers = [e.Offer(j, snap[j].x, snap[j].f, 1) for j in (0, 1, 3, 4)]
    assert [o.sender for o in run.two_choices(20, 2, offers)] == [1, 3]                                                      # equal claims: the smaller sender first
    run.arm = "SV"; assert [o.sender for o in run.two_choices(20, 2, offers)] == [3, 1]
    drawn = {(a.sender, b.sender) for step in range(1, 201) for i in range(16) for run.arm in ["RV"] for a, b in [run.two_choices(step, i, offers)]}
    assert len(drawn) == 12 and all(a != b for a, b in drawn)                                                                # every ordered pair of different offers occurs
    counts = {}
    for step in range(1, 201):
        for i in range(16): counts[run.two_choices(step, i, offers)[0].sender] = counts.get(run.two_choices(step, i, offers)[0].sender, 0) + 1
    assert all(abs(c - 800) < 120 for c in counts.values()), counts                                                         # 5 standard deviations are 122
    a = tapes2.make_tape(1); b = tapes2.make_tape(1); assert a.digest() == b.digest() != tapes2.make_tape(2).digest()
    for bad in (-1, True, 1.0, "1"):
        try: tapes2.make_tape(bad); raise SystemExit("bad seed accepted")
        except ValueError: pass


if __name__ == "__main__":
    by_hand(); jobs = [(w, env, arm) for w in WORLDS for env in ("FAULTY", "CHANGING", "BOTH", "RATE12") for arm in e.ARMS]
    with ProcessPoolExecutor(int((sys.argv[1:] or [4])[0])) as pool: ok = list(pool.map(compare, jobs, chunksize=6))
    if not all(ok): print("DIFFERENT:", [j for j, o in zip(jobs, ok) if not o][:6]); sys.exit(1)
    print(f"cases by hand: all right | {len(jobs)} runs on {len(WORLDS)} constructed worlds: both programs agree in every line, digest and mean")
