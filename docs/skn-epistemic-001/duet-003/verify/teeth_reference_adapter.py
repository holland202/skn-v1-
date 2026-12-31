"""Plants ten faults in a copy of the reference engine's text and runs the vectors on each, to show that the adapter can fail."""
import subprocess, sys, tempfile, os, hashlib
here = os.path.dirname(os.path.abspath(__file__)); src = open(sys.argv[1]).read(); adapter = open(os.path.join(here, "run_vectors_on_reference.py")).read()
FAULTS = {
    "tie goes to the largest sender": ("key=lambda p: (-p.value, p.sender)", "key=lambda p: (-p.value, -p.sender)"),
    "age limit 20": ("if arm not in (2, 4) or t - p.measured <= 15]", "if arm not in (2, 4) or t - p.measured <= 20]"),
    "limit cut to 0.053": ("THETA = 2.5 * math.sqrt(2.0) * 0.015", "THETA = 0.053"),
    "refresh at 24": ("agent.stagnation == 25", "agent.stagnation == 24"),
    "moves on an equal reading": ("if value > agent.value:", "if value >= agent.value:"),
    "wrong prefix": ('b"SKN-EPISTEMIC-001|v2|"', 'b"SKN-EPISTEMIC-001|v1|"'),
    "window reversed": ("[((x >> l) | (x << (N - l))) & 127]", "[int(format(((x >> l) | (x << (N - l))) & 127, '07b')[::-1], 2)]"),
    "refused agent keeps the state": ("current[i] = Agent(instance, x, None, None, None, pending=True)", "current[i] = Agent(instance, chosen.x, None, None, None, pending=True)"),
    "plain sum": ("return math.fsum(phi[l][((x >> l) | (x << (N - l))) & 127]\n                     for l in range(N)) / N", "s = 0.0\n    for l in range(N): s += phi[l][((x >> l) | (x << (N - l))) & 127]\n    return s / N"),
    "send step not checked": ("if sent != step:", "if False:"),
}
bad = 0
for name, (old, new) in FAULTS.items():
    assert src.count(old) == 1, name
    broken = src.replace(old, new)
    with tempfile.TemporaryDirectory() as d:
        e, a = os.path.join(d, "engine.py"), os.path.join(d, "adapter.py")
        open(e, "w").write(broken); open(a, "w").write(adapter.replace(hashlib.sha256(src.encode()).hexdigest(), hashlib.sha256(broken.encode()).hexdigest()))
        out = subprocess.run([sys.executable, a, e, sys.argv[2]], capture_output=True, text=True)
    hits = [ln.split()[1] for ln in out.stdout.splitlines() if ln.startswith("FAIL")]
    bad += not hits; print("ok  " if hits else "FAIL", name + ":", ", ".join(hits) or out.stderr[-200:])
print(len(FAULTS), "faults,", bad, "not caught"); sys.exit(bool(bad))
