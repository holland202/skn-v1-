"""Plants six endpoint faults in a copy of ChatGPT's engine and counts the vectors that fail.

    python teeth_reference_endpoint.py PATH/skn_ref_pure.py at_vectors.json at_vectors_endpoint.json
"""
import hashlib, os, subprocess, sys, tempfile
here = os.path.dirname(os.path.abspath(__file__)); src = open(sys.argv[1]).read(); adapter = open(os.path.join(here, "run_vectors_on_reference.py")).read()
pin = lambda text: hashlib.sha256(text.encode()).hexdigest()
STEP, MEAN = "math.fsum(fitness(phi, a.x) for a in agents) / M", "mean_fitness=math.fsum(means) / len(means)"
FAULTS = {"pending newcomers left out": (STEP, "math.fsum(fitness(phi, a.x) for a in agents if not a.pending) / M"),
          "claims counted instead of true values": (STEP, "math.fsum(fitness(phi, a.x) if a.value is None else a.value for a in agents) / M"),
          "slot 15 left out": (STEP, "math.fsum(fitness(phi, a.x) for a in agents[:15]) / M"),
          "divided by 200 steps": (MEAN, "mean_fitness=math.fsum(means) / 200"),
          "step 200 left out": (MEAN, "mean_fitness=math.fsum(means[:-1]) / 179"),
          "step 21 left out": (MEAN, "mean_fitness=math.fsum(means[1:]) / 179")}
missed = 0
for name, (old, new) in FAULTS.items():
    assert src.count(old) == 1, name
    broken = src.replace(old, new)
    with tempfile.TemporaryDirectory() as d:
        e, a = os.path.join(d, "engine.py"), os.path.join(d, "adapter.py")
        open(e, "w").write(broken); open(a, "w").write(adapter.replace(pin(src), pin(broken)))
        n = [sum(ln.startswith("FAIL") for ln in subprocess.run([sys.executable, a, e, f], capture_output=True, text=True).stdout.splitlines()) for f in sys.argv[2:4]]
    missed += not n[1]; print("caught" if n[1] else "MISSED", f"{name}: first 30 vectors {n[0]}, X9 {n[1]}")
print(len(FAULTS), "faults, missed by X9:", missed); sys.exit(bool(missed))
