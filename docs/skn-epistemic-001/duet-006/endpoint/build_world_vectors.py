"""X10: whole runs in which every one of the 16 true values changes at every step. Answers Gemini's reply of 2026-12-31, section 3.

    python build_world_vectors.py PATH/build_vectors.py at_vectors_world.json
No engine is imported. The readings are chosen so that every position can be written down by rule:
  - Every reading is 0, except below. So nobody climbs, and nobody refreshes a claim before step 200 in a way that moves it.
  - One step before each replacement (19, 29, ... 189) every slot reads a claim above all earlier ones, so all 16 move by one known bit.
  - At a replacement the newcomer therefore meets only fresh claims, all different. In every second epoch it reads the chosen claim again (A3 and A4 allow),
    in the others it reads 0 (A3 and A4 refuse, and the newcomer waits one step).
The landscape: all 20 tables change at every step. Table 0 has its own value for each of the 32 states in use, the other 19 share one value per step.
The numbers come from Python's generator with a text label, never from a study seed.
"""
import json, math, random, sys
text = open(sys.argv[1]).read()
exec(text[:text.index("V = []\n")])                       # the helpers of build_vectors.py, without its vectors
r = random.Random("skn-epistemic-001 X10")
grid = lambda: r.randrange(1, 4096) / 4096
EPOCHS = range(20, 200, 10)
HIGH = 0b10110 << 7                                       # fixed upper bits, so that every state is 0..31 plus a constant
worth = {t: [grid() for _ in range(32)] for t in range(1, 201)}
rest = {t: grid() for t in range(1, 201)}
true = lambda t, x: math.fsum([worth[t][x - HIGH]] + [rest[t]] * 19) / 20.0      # pin B2
tables = lambda t: [[0, u, hx(v)] for u, v in enumerate(worth[t])]
land = dict(default=hx(rest[1]), set=tables(1))
shifts = {t: dict(loci=list(range(20)), default=hx(rest[t]), set=tables(t)) for t in range(2, 201)}
first = [HIGH + x for x in r.sample(range(32), 16)]
flips = {t: {s: r.randrange(5) for s in range(16)} for t in range(1, 201)}
spare = {t: {s: HIGH + r.randrange(32) for s in range(16)} for t in range(1, 201)}
victims = {t: sorted(r.sample(range(16), 2)) for t in EPOCHS}
rank = {t: r.sample(range(16), 16) for t in EPOCHS}
claim = {t: [0.5 + n / 64 + rank[t][s] / 1024 for s in range(16)] for n, t in enumerate(EPOCHS)}       # exact in float32, rising from epoch to epoch
ring = lambda i: sorted((i + o) % 16 for o in (-2, -1, 1, 2))
best = {(t, i): max((j for j in ring(i) if j not in victims[t]), key=lambda j: claim[t][j]) for t in EPOCHS for i in victims[t]}
again = lambda t: (t // 10) % 2 == 0                      # epochs in which the newcomer reads the chosen claim again
read = {t: {"*": 0.0} for t in range(1, 201)}
for t in EPOCHS:
    read[t - 1] = {s: claim[t][s] for s in range(16)}
    if again(t): read[t].update({i: claim[t][best[t, i]] for i in victims[t]})


def positions(arm):
    """Where all 16 slots are after each step, by the rules of the arm."""
    x, out = list(first), {1: list(first)}
    for t in range(2, 201):
        if t + 1 in EPOCHS: x = [q ^ (1 << flips[t][s]) for s, q in enumerate(x)]
        if t in EPOCHS:
            old = list(x)
            for i in victims[t]:
                keeps = arm in ("A1", "A2", "A5") or (arm in ("A3", "A4") and again(t))
                x[i] = old[best[t, i]] if keeps else spare[t][i]
        out[t] = list(x)
    return out


step_sum = lambda after, v: dict(kind="step_sum", after=after, value=hx(v))
V = []
for arm in ("A0", "A1", "A2", "A3", "A4", "A5"):
    where = positions(arm)
    sums = {t: math.fsum(true(t, x) for x in where[t]) for t in where}
    v = case(f"X10-world-{arm}", arm, 1, 200, {}, victims, [step_sum(t, sums[t]) for t in range(1, 201)]
             + [dict(kind="f_bar", value=hx(math.fsum(sums[t] for t in range(21, 201)) / 2880))],
             land=land, shifts=shifts, read=read, flips=flips, fallback=spare, note="every true value changes at every step")
    v["kind"], v["initial"] = "run", first
    V.append(v)
json.dump(dict(format="skn-epistemic-001 vectors 3", master=str(MASTER), theta_res=hx(THETA), vectors=V), open(sys.argv[2], "w"), separators=(",", ":"))
print(len(V), "vectors,", sum(len(v["expect"]) for v in V), "expected values")
