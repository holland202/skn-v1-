"""Runs at_vectors.json on ChatGPT's reference engine (skn-v1- 62955ce, skn_ref_pure.py), without touching its rules.

    python run_vectors_on_reference.py PATH/skn_ref_pure.py PATH/at_vectors.json

The engine only runs whole episodes, so this file loads its source and makes six text replacements: a start step, a last step, starting agents,
a hook after each step, a hook on each sent frame, and an early return that also hands over the step means the engine itself has kept. Each replacement must match exactly once, or the script stops.
Every rule (select, decode, measure, update, replacement) is ChatGPT's own text. Written by Claude Opus 5.6, directed by Chad Edward Holland.
"""
import hashlib
import json
import sys

PINNED = "84162b404361bcde75a9bab6f78d9fd8f3eb6fefe0c2a23afd4a0529feccc6ae"
src = open(sys.argv[1]).read()
plain = type(sys)("plain"); sys.modules["plain"] = plain          # the engine without any change, for whole runs
if hashlib.sha256(src.encode()).hexdigest() != PINNED: raise SystemExit("not the pinned reference engine")
exec(compile(src, "skn_ref_pure.py", "exec"), plain.__dict__)
for old, new in (
    ("def run(tape, arm):", "def run(tape, arm, start, last, agents0, inst0, after, on_frame):"),
    ("    next_instance = M\n", "    next_instance = inst0\n"),
    ("    agents = tuple(fresh(i, x, 1, i) for i, x in enumerate(tape.initial))\n    for t in range(1, T + 1):", "    agents = agents0\n    for t in range(start, last + 1):"),
    ("                        frames.update(", "                        on_frame(t, i, frame)\n                        frames.update("),
    ("        if t >= 21:\n", "        after(t, agents, [fitness(phi, a.x) for a in agents], lines)\n        if t >= 21:\n"),
    ("    if queries != {(t, i)", "    return tx, rx, means\n    if queries != {(t, i)"),
):
    if src.count(old) != 1: raise SystemExit(f"replacement does not match once: {old!r}")
    src = src.replace(old, new)
ref = type(sys)("ref"); sys.modules["ref"] = ref
exec(compile(src, "skn_ref_pure.py (with hooks)", "exec"), ref.__dict__)
num = lambda v: None if v is None else float.fromhex(v)


def dense(land):
    t = [[num(land["default"])] * 128 for _ in range(20)]
    for l, u, v in land["set"]: t[l][u] = num(v)
    return t


def landscape(v):
    phi = dict(enumerate(dense(v["landscape"])))
    if v["shift"]: full = dense(v["shift"]); phi.update({l: full[l] for l in v["shift"]["loci"]})
    return [f"f({x}) = {ref.fitness(phi, x)!r}, expected {num(w)!r}" for x, w in v["expect"] if ref.fitness(phi, x) != num(w)]


def frame(v):
    x, f, tm, ts, o, s = v["fields"]
    key = ref.key_for(int(v["master"]))
    got = ref.encode(ref.Agent(0, x, num(f), tm, o), ts, s, key).hex()
    return [] if key.hex() == v["key"] and got == v["expect"] else ["frame bytes"]


def given_frames(v, master):
    """AT-08a: its engine has no delivery hook, so its own decode and select are called on the given frames."""
    (where, frames), = v["delivered"].items(); t, i = map(int, where.split(":"))
    seen, got, why = set(), [], {}
    for f in frames:
        p, status = ref.decode(bytes.fromhex(f), t, i, ref.key_for(master), seen)
        if p is None: why[status] = why.get(status, 0) + 1
        else: got.append(p)
    want = next(w["value"] for w in v["expect"] if w["kind"] == "dropped")
    dec = next(w["value"] for w in v["expect"] if w["kind"] == "decision")
    return [] if why == want and len(got) == dec[2] and ref.select(got).sender == dec[1] else [f"{why} {got}"]


def tape_of(v, master, module):
    rows = lambda name, conv: {int(t): tuple(conv(q) for q in c[name]) for t, c in v["cells"].items()}
    shifts = {}
    for t, s in v["shifts"].items(): full = dense(s); shifts[int(t)] = {l: tuple(full[l]) for l in s["loci"]}
    return module.Tape(0, master, dict(enumerate(map(tuple, dense(v["landscape"])))), shifts, rows("u_glitch", num), rows("z_gauss", num), rows("u_unif", num),
                       {int(t): tuple(s) for t, s in v["victims"].items()}, rows("fallback", int), rows("flips", int), tuple(v.get("initial", ())))


def whole(v, master):
    """X9: the unchanged engine, its normal entry point and the mean it reports. Step sums are not visible there, so only f_bar is compared."""
    _, summary = plain.run(tape_of(v, master, plain), int(v["arm"][1]))
    want = next(num(w["value"]) for w in v["expect"] if w["kind"] == "f_bar")
    return [] if summary["mean_fitness"] == want else [f"mean_fitness got {summary['mean_fitness']!r} expected {want!r}"]


def episode(v, master):
    tape = tape_of(v, master, ref)
    snaps, truths, sent, lines = {}, {}, [], []
    def after(t, agents, f, all_lines): snaps[t] = agents; truths[t] = f; lines[:] = all_lines
    a0 = tuple(ref.Agent(a[0], a[1], num(a[2]), a[3], a[4], a[5], bool(a[6])) for a in v["agents_before"])
    tx, rx, means = ref.run(tape, int(v["arm"][1]), v["first_step"], v["last_step"], a0, v["next_instance"], after, lambda t, i, f: sent.append((t, i, f.hex())))
    bad = []
    for w in v["expect"]:
        k = w["kind"]
        if k == "state":
            a = snaps[w["after"]][w["slot"]]; want = list(w["value"]); want[2] = num(want[2])
            got = [a.instance, a.x, a.value, a.measured, a.measurer, a.stagnation, int(a.pending)]
        elif k == "decision":
            p = next(q.split() for q in lines if q.startswith(f"R {w['step']} {w['slot']} "))
            want, got = w["value"], [p[3], None if p[4] == "-" else int(p[4]), int(p[5])]
        elif k == "bytes": want, got = w["value"], [tx, rx]
        elif k == "truth": want, got = num(w["value"]), truths[w["after"]][w["slot"]]
        elif k == "step_sum": want, got = num(w["value"]), means[w["after"] - max(v["first_step"], 21)] * 16
        elif k == "sent": want, got = True, (w["step"], w["receiver"], w["value"]) in sent
        else: raise ValueError(k)
        if got != want: bad.append(f"{k} {w.get('after', w.get('step', ''))} got {got} expected {want}")
    return bad


doc = json.load(open(sys.argv[2])); fails = 0; skipped = []
for v in doc["vectors"]:
    if v.get("reverse_delivery"): skipped.append(v["id"]); continue
    bad = landscape(v) if v.get("kind") == "landscape" else frame(v) if v.get("kind") == "frame" else whole(v, int(doc["master"])) if v.get("kind") == "run" else given_frames(v, int(doc["master"])) if v["delivered"] else episode(v, int(doc["master"]))
    fails += bool(bad)
    print("FAIL" if bad else "ok  ", v["id"], "; ".join(bad))
print(f"{len(doc['vectors']) - len(skipped)} vectors run, {fails} failed. Not run, because this engine never receives frames out of order: {', '.join(skipped)}")
sys.exit(1 if fails else 0)
