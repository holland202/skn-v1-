#!/usr/bin/env python3
"""feasibility.py - counts for the draft design SKN-EPISTEMIC-001.

  python3 feasibility.py              # prints the counts, checks 13 statements about them, exit 0
  python3 feasibility.py --sabotage   # feeds wrong design numbers to the checks, exit 1

EXPLORATORY. It runs NO arm: no agent moves, nothing is inherited, no arm is compared. It only sizes the
design ChatGPT summarised on principia issue 183 (comment 8227863028). Needs numpy. Its seeds are hashes of
the text in TAG and are burnt: they must not be used in the study.
"""
import hashlib
import itertools
import math
import sys
import time
from fractions import Fraction

import numpy as np

SAB = "--sabotage" in sys.argv
TAG = "SKN-EPISTEMIC-001/duet-feasibility-1230"
N, K = 20, 6                       # draft design
AGENTS, DEGREE, STEPS = 16, 4, 200
EVENTS = list(range(20, 191, 10))  # two replacements at each
PER_EVENT = 2
if SAB:                            # wrong numbers: the checks below must notice
    AGENTS, DEGREE, K, EVENTS = 12, 5, 0, EVENTS[:-1]

OK = []


def check(name, cond):
    OK.append(bool(cond))
    print(f"  {'ok  ' if cond else 'FAIL'} {name}")


def rng(stream, world):
    h = hashlib.sha256(f"{TAG}|{stream}|{world}".encode()).digest()
    return np.random.default_rng(int.from_bytes(h[:16], "big"))


def landscape(world):
    """Adjacent NK: locus i depends on itself and the next K loci, table entries uniform on [0,1)."""
    return rng("landscape", world).random((N, 1 << (K + 1)))


def everything(tab):
    """True value of all 2^N states."""
    s = np.arange(1 << N, dtype=np.uint32)
    d = s | (s.astype(np.uint64) << np.uint64(N)).astype(np.uint64)
    out = np.zeros(1 << N)
    for i in range(N):
        out += tab[i][((d >> np.uint64(i)) & np.uint64((1 << (K + 1)) - 1)).astype(np.int64)]
    return out / N


def one(tab, s):
    d = s | (s << N)
    return sum(tab[i][(d >> i) & ((1 << (K + 1)) - 1)] for i in range(N)) / N


print("1. TURNOVER, exact")
slots = len(EVENTS) * PER_EVENT
survive = Fraction(AGENTS - PER_EVENT, AGENTS) ** len(EVENTS)
adjacent = Fraction(DEGREE, AGENTS - 1)
print(f"  events {len(EVENTS)}, replacements {slots}, agents {AGENTS}: {slots / AGENTS:.2f} replacements per place")
print(f"  mean life if drawn at random: {AGENTS // PER_EVENT * 10} steps = as many queries")
print(f"  chance that a place is never replaced: {float(survive):.4f}, expected places {float(AGENTS * survive):.2f}")
print(f"  chance that the two newcomers of one event are neighbours: {adjacent} = {float(adjacent):.4f}, "
      f"expected events per run {float(adjacent * len(EVENTS)):.2f}")
lost = 2 * adjacent * len(EVENTS)
print(f"  packets per run at one per neighbour: {slots * DEGREE}; if a newcomer cannot send in the event it arrives: "
      f"{float(slots * DEGREE - lost):.1f} on average")
check("18 events, 36 replacements", (len(EVENTS), slots) == (18, 36))
check("neighbouring newcomers in 4/15 of the events", adjacent == Fraction(4, 15))
check("144 packets per run", slots * DEGREE == 144)

print("2. BUDGET, exact")
q = AGENTS * STEPS
print(f"  queries per run {q} of {1 << N} states = {100 * q / (1 << N):.3f}%")
print(f"  looking at all {N} one-bit neighbours costs {N} queries = {N} steps; a mean life holds "
      f"{AGENTS // PER_EVENT * 10 / N:.1f} such looks")
print(f"  checking all {DEGREE} packets costs {DEGREE} queries = {100 * DEGREE / (AGENTS // PER_EVENT * 10):.1f}% of a mean life")
check("3200 queries", q == 3200)

print("3. PACKET, exact")
state, tag32, tag16 = math.ceil(N / 8), 32, 16
print(f"  46 bytes - full HMAC-SHA-256 tag {tag32} = {46 - tag32} for content; state needs {state}")
print(f"  46 bytes - tag cut to {tag16} = {46 - tag16} for content")
check("14 bytes of content beside a full tag", 46 - tag32 == 14)

print("4. LANDSCAPES (6 of them, all states computed)")
rows = []
t0 = time.time()
for w in range(6):
    v = everything(landscape(w))
    idx = np.arange(1 << N, dtype=np.uint32)
    top = np.ones(1 << N, bool)
    for b in range(N):
        top &= v > v[idx ^ np.uint32(1 << b)]
    rows.append((v.mean(), v.std(), v.max(), int(top.sum()), v[top].mean()))
    if w == 1:
        peaks1 = top
sec = (time.time() - t0) / 6
r = np.array(rows)
print("  world  mean    sd      best    peaks  mean peak")
for w, x in enumerate(rows):
    print(f"  {w}      {x[0]:.4f}  {x[1]:.4f}  {x[2]:.4f}  {x[3]:5d}  {x[4]:.4f}")
print(f"  a value outside [0,1] needs an error of {1 - r[:, 2].max():.3f} at the best state seen")
tab = landscape(0)
v = everything(tab)
probe = [int(x) for x in rng("probe", 0).integers(0, 1 << N, 200)]
check("fast table = slow definition on 200 states", max(abs(one(tab, s) - v[s]) for s in probe) < 1e-12)
check("rugged: more than 500 peaks in every world", r[:, 3].min() > 500)
check("best value stays below 0.9: clipping at 1 cannot bite without an error above 0.1", r[:, 2].max() < 0.9)

print("5. WHAT 'PARTIAL SHIFT' MEANS FOR 'STALE BUT ACCURATE'")
print("  a) m of the 20 tables redrawn whole. Share of states whose value moves by at most eps:")
grid = 2000
u = np.linspace(-1, 1, 2 * grid + 1)
tri = (1 - np.abs(u))
tri /= tri.sum()
print("      m    sd of change   eps=0.01  eps=0.02  eps=0.05")
share = {}
dist = np.array([1.0])
for m in range(1, N + 1):
    dist = np.convolve(dist, tri) if m == 1 else np.fft.irfft(
        np.fft.rfft(dist, 1 << 17) * np.fft.rfft(tri, 1 << 17), 1 << 17)[: len(dist) + len(tri) - 1]
    if m in (1, 2, 5, 10, 20):
        x = (np.arange(len(dist)) - (len(dist) - 1) / 2) / grid / N
        share[m] = [float(dist[np.abs(x) <= e + 1e-12].sum()) for e in (0.01, 0.02, 0.05)]
        print(f"      {m:2d}   {math.sqrt(m / 6) / N:.4f}         " + "    ".join(f"{s:.3f}" for s in share[m]))
print("  b) a share q of all table entries redrawn. Share of states with exactly the old value, (1-q)^20:")
keep = {q_: (1 - q_) ** N for q_ in (0.01, 0.02, 0.05, 0.1, 0.2)}
print("      " + "  ".join(f"q={q_}: {k:.3f}" for q_, k in keep.items()))
# the same two numbers, counted on a real table
old = everything(landscape(1))
t = landscape(1).copy()
t[:5] = rng("shift", 1).random((5, t.shape[1]))
new = everything(t)
got = float((np.abs(new - old) <= 0.02).mean())
drop = float((old - new)[peaks1].mean())
expect = 5 / N * (float(old[peaks1].mean()) - 0.5)
atpeak = float((np.abs(new - old)[peaks1] <= 0.02).mean())
t = landscape(1).copy()
mask = rng("entries", 1).random(t.shape) < 0.05
t[mask] = rng("newentries", 1).random(int(mask.sum()))
got2 = float((everything(t) == old).mean())
print(f"      counted on one landscape: m=5, eps=0.02: {got:.3f}; q=0.05: {got2:.3f}")
print(f"      the same shift at the {int(peaks1.sum())} old peaks, the states worth passing on: the old value is "
      f"{drop:.3f} too high on average (expected {expect:.3f}); within 0.02 for {atpeak:.3f} of them")
check("old peaks are overvalued after the shift", drop > 0.01)
check("m=5 redrawn whole: a counted share within 0.1 of the computed one", abs(got - share[5][1]) < 0.1)
check("q=0.05: a counted share within 0.15 of the computed one", abs(got2 - keep[0.05]) < 0.15)

print("6. HONEST BUT CHOSEN: a sender passes on the best of m readings with error sd s")
print("  how far that claim lies above the true value, in units of s, all states equal (worst case):")
z = rng("best", 0).standard_normal((200000, 80))
best = {m: float(z[:, :m].max(1).mean()) for m in (1, 5, 20, 80)}
print("      " + "  ".join(f"m={m}: {b:.2f}" for m, b in best.items()))
far = float((np.abs(z[:, :20].max(1) - rng("again", 0).standard_normal(200000)) > 2 * math.sqrt(2)).mean())
print(f"  a check at two sd of (claim - new reading) refuses {100 * far:.1f}% of such honest claims, not 4.6%")
check("best of 20 lies 1.87 sd too high (known value 1.867)", abs(best[20] - 1.867) < 0.02)

print("7. WORLDS NEEDED for one paired contrast, normal approximation")


def zq(p):
    lo, hi = -10.0, 10.0
    for _ in range(200):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if 0.5 * math.erfc(-mid / math.sqrt(2)) < p else (lo, mid)
    return (lo + hi) / 2


print("      effect / sd between worlds   1 test   family of 4   (two-sided 0.05, power 0.90)")
need = {}
for e in (1.0, 0.5, 0.3, 0.2, 0.1):
    need[e] = [math.ceil(((zq(1 - 0.05 / f / 2) + zq(0.9)) / e) ** 2) for f in (1, 4)]
    print(f"      {e:<28} {need[e][0]:<8} {need[e][1]}")
print("  interaction against main effect, equal and independent errors per arm: sd x", math.sqrt(4 / 1), "-> worlds x", 4)
print("  Bonferroni 4, bootstrap B=100000: ranks", math.ceil(100000 * 0.05 / 8), "and", 100001 - math.ceil(100000 * 0.05 / 8))
print("  same rule at 6 (as in SWARM-KNOWLEDGE-003):", math.ceil(100000 * 0.05 / 12), "and", 100001 - math.ceil(100000 * 0.05 / 12))
check("the rank rule gives 417 and 99584 for six, as in SWARM-KNOWLEDGE-003",
      (math.ceil(100000 * 0.05 / 12), 100001 - math.ceil(100000 * 0.05 / 12)) == (417, 99584))

print(f"CHECKS {sum(OK)} of {len(OK)}")
stable = [f"{x:.6f}" for x in r[:, :3].ravel()] + [str(int(x)) for x in r[:, 3]]
print("DIGEST", hashlib.sha256("|".join(stable).encode()).hexdigest())
print(f"(time: {sec:.2f} s per full landscape here; not part of the digest)", file=sys.stderr)
sys.exit(0 if all(OK) else 1)
