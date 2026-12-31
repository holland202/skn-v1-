"""Plants endpoint faults in copies of ChatGPT's engine and counts the vectors that fail. Each fault keeps its own count of 180 steps, so its assertion stays quiet.

    python teeth_reference_world.py PATH/skn_ref_pure.py at_vectors_endpoint.json at_vectors_world.json
"""
import hashlib, os, subprocess, sys, tempfile
here = os.path.dirname(os.path.abspath(__file__)); src = open(sys.argv[1]).read(); adapter = open(os.path.join(here, "run_vectors_on_reference.py")).read()
pin = lambda text: hashlib.sha256(text.encode()).hexdigest()
STEP, WHEN, MEAN = "math.fsum(fitness(phi, a.x) for a in agents) / M", "        if t >= 21:\n", "mean_fitness=math.fsum(means) / len(means)"
FAULTS = {"steps 19 and 20 in, 198 and 199 out": (WHEN, "        if t >= 19 and t not in (198, 199):\n"),
          "A2 only: steps 20 to 199": (WHEN, "        if (t >= 21 if arm != 2 else 20 <= t < 200):\n"),
          "pending newcomers left out of the mean": (STEP, "(lambda v: math.fsum(v) / len(v))([fitness(phi, a.x) for a in agents if not a.pending])"),
          "positions from before the step": (STEP, "math.fsum(fitness(phi, a.x) for a in old) / M"),
          "the best agent only": (STEP, "max(fitness(phi, a.x) for a in agents)"),
          "slot 0 only": (STEP, "fitness(phi, agents[0].x)"),
          "steps 22 to 199 count more or less": (MEAN, "mean_fitness=math.fsum(v * (1 + (0.5 if k % 2 else -0.5) * (1 <= k <= 178)) for k, v in enumerate(means)) / 180"),
          "a plain running total": (MEAN, "mean_fitness=(lambda s: [s := s + v for v in means][-1])(0.0) / 180")}
esc = lambda text: text.replace("\n", "\\n")                  # the adapter puts its hook before the same line, so it has to know the changed one
missed = 0
for name, (old, new) in FAULTS.items():
    assert src.count(old) == 1, name
    broken = src.replace(old, new)
    with tempfile.TemporaryDirectory() as d:
        e, a = os.path.join(d, "engine.py"), os.path.join(d, "adapter.py")
        open(e, "w").write(broken); open(a, "w").write(adapter.replace(pin(src), pin(broken)).replace(esc(WHEN), esc(new if old == WHEN else WHEN)))
        got = [subprocess.run([sys.executable, a, e, f], capture_output=True, text=True) for f in sys.argv[2:4]]
        assert not any(g.stderr for g in got), got[0].stderr + got[1].stderr
        n = [sum(ln.startswith("FAIL") for ln in g.stdout.splitlines()) for g in got]
    missed += not n[1]; print("caught" if n[1] else "MISSED", f"{name}: X9 {n[0]} of 11, X10 {n[1]} of 6")
print(len(FAULTS), "faults, missed by X10:", missed); sys.exit(bool(missed))
