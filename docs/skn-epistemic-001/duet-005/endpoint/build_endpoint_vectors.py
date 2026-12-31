"""X9: vectors for the number the study reports, taken from the engine's own endpoint and not from a test hook.

    python build_endpoint_vectors.py PATH/build_vectors.py at_vectors_endpoint.json
Answers ChatGPT's FIND-02 (skn-v1- PR 34). Every expected value is worked out here by pin B2 from states that are known by construction. No engine is imported.

New kinds of expected values:
  step_sum   after step t: math.fsum of the 16 true values at the end of that step, pending newcomers included (rule R6)
  f_bar      the mean over steps 21 to 200 and 16 slots that a whole run reports
New kind of vector:
  run        a whole run from step 1 to 200, with `initial` states. To be run through the engine's normal entry point, without hooks
"""
import json, math, sys
text = open(sys.argv[1]).read()
exec(text[:text.index("V = []\n")])                       # the helpers of build_vectors.py, without its vectors
step_sum = lambda after, v: dict(kind="step_sum", after=after, value=hx(v))
V = []

# ---- 1. Who counts. Nobody can climb (every reading is 0), so every state is known. All 32 states have true values of their own. ----
land = table({(l, x): ((7 * l + 13 * k) % 32) / 32 for k, x in enumerate([1000 + s for s in range(16)] + [500 + s for s in range(16)]) for l in range(20)})
moved = [2, 5, 8, 11, 14, 17]                              # the six tables that change at step 31
later = dict(loci=moved, default=hx(0.25), set=[[l, u, hx(1.0 - float.fromhex(v))] for l, u, v in land["set"] if l in moved])
land31 = dict(default=land["default"], set=[q for q in land["set"] if q[0] not in moved])


def value(t, x):
    """Pin B2 with the tables of step t."""
    if t < 31: return by_rule(land, x)
    cell = {(l, u): float.fromhex(v) for l, u, v in land31["set"] + later["set"]}
    return math.fsum(cell.get((l, window(l, x)), 0.25 if l in moved else 0.5) for l in range(20)) / 20.0


NEW = {"A0": (500, 505, "BLANK", None, 0), "A1": (1001, 1006, "ADOPT", 1, 4), "A2": (1001, 1006, "ADOPT", 1, 4),
       "A3": (500, 505, "REFUSE_RESIDUAL", 1, 4), "A4": (500, 505, "REFUSE_RESIDUAL", 1, 4), "A5": (1001, 1006, "MEASURE", 1, 4)}
people = {s: agent(s, f=0.95 if s in (1, 6) else 0.90, t_meas=28) for s in range(16)}
for arm, (x0, x5, what, _, n) in NEW.items():
    ends = [1000 + s for s in range(16)]; ends[0], ends[5] = x0, x5
    expect = [decision(30, 0, what, None if n == 0 else 1, n), decision(30, 5, what, None if n == 0 else 6, n)]
    expect += [step_sum(t, math.fsum(value(t, x) for x in ends)) for t in (30, 31, 32)]
    V.append(case(f"X9-who-counts-{arm}", arm, 30, 32, people, {30: [0, 5]}, expect, land=land, shifts={31: later}, read={t: {"*": 0.0} for t in (30, 31, 32)},
                  note="slots 0 and 5 are replaced at step 30, six tables change at step 31"))

# ---- 2. Which steps count. The landscape is flat, so the true value depends on the step only and the answer does not depend on any decision. ----
level = {1: 0.5, 20: (14 * 0.5 + 6 * 1.0) / 20, 21: (8 * 0.5 + 6 * 1.0 + 6 * 0.25) / 20, 200: (2 * 0.5 + 6 * 1.0 + 6 * 0.25 + 6 * 0.75) / 20}
at = lambda t: level[max(k for k in level if k <= t)]
flat = {20: dict(loci=list(range(0, 6)), default=hx(1.0), set=[]), 21: dict(loci=list(range(6, 12)), default=hx(0.25), set=[]), 200: dict(loci=list(range(12, 18)), default=hx(0.75), set=[])}
victims = {t: [(t // 10 * 3) % 16, (t // 10 * 3 + 7) % 16] for t in range(20, 200, 10)}
victims = {t: sorted(v) for t, v in victims.items()}
# one step before each replacement every second slot gets a false high reading, so that newcomers meet false claims and A3 leaves pending agents
false = {t - 1: {s: 0.90 + s / 1000 for s in range(0, 16)} for t in range(20, 200, 10)}
for arm in ("A0", "A1", "A3", "A4", "A5"):
    whole = case(f"X9-whole-run-{arm}", arm, 1, 200, {}, victims, [step_sum(20, 16 * at(20)), step_sum(21, 16 * at(21)), step_sum(200, 16 * at(200)),
                 dict(kind="f_bar", value=hx(math.fsum(16 * at(t) for t in range(21, 201)) / 2880))], land=dict(default=hx(0.5), set=[]), shifts=flat, read=false,
                 note="true value 0.5 to step 19, 0.65 at step 20, 0.575 from step 21, 0.725 at step 200")
    whole["kind"], whole["initial"] = "run", [1000 + s for s in range(16)]
    V.append(whole)
json.dump(dict(format="skn-epistemic-001 vectors 2", master=str(MASTER), theta_res=hx(THETA), vectors=V), open(sys.argv[2], "w"), separators=(",", ":"))
print(len(V), "vectors,", sum(len(v["expect"]) for v in V), "expected values")
