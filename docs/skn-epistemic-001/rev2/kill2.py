"""Plant one fault at a time in engine2.py or tapes2.py: test_rev2.py has to fail each time."""
import os, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
F = [("engine2.py", a, b) for a, b in [
    ("u_glitch[t - 1][i] < self.p_glitch", "u_glitch[t - 1][i] <= self.p_glitch * 1.01"), ("+ SIGMA * self", "+ 1.0001 * SIGMA * self"), ("min(max(r, 0.0), 1.0)", "r"), ("if r > a.f else a._replace(stag", "if r >= a.f else a._replace(stag"),
    ("stag=a.stag + 1", "stag=min(a.stag + 1, 24)"), ("key=lambda o: (-o.claim, o.sender)", "key=lambda o: (-o.claim, -o.sender)"), ("(order[1], order[0]) if self.arm[0] == \"S\"", "(order[2], order[0]) if self.arm[0] == \"S\""),
    ("rest[int(self.tape.pick2[t - 1][i] * len(rest))]", "rest[int(self.tape.pick1[t - 1][i] * len(rest))]"), ("for d in (-2, -1, 1, 2)", "for d in (-3, -1, 1, 2)"), (" if j not in victims]", "]"), ("f32(snap[j].f)", "snap[j].f"),
    ("abs(r - one.claim) <= THETA", "abs(r - one.claim) < THETA"), ("abs(r - claim) <= THETA: say, go", "abs(r - claim) < THETA: say, go"), ("elif r > a.f: say, go", "elif r >= a.f: say, go"), ("if a.look is not None: return self.second_look(t, i, a)", "if a.look is not None and a.stag == 0: a = a._replace(look=None)"),
    ("if a.stag == W_STAG", "if a.stag == W_STAG - 1"), ("self.climb(t, i, Agent(inst, one.x, one.claim, one.t_meas))", "Agent(inst, one.x, one.claim, one.t_meas)"), ("else self.survivor(t, i, snap[i])", "else self.survivor(t, i, snap[i - 1])"), ("self.shift(t)\n", "pass\n"),
    ("self.tables[l] = list(row)", "self.tables[l] = list(row)[::-1]"), ("math.fsum(self.tables[l][y >> l & MASK]", "math.fsum(self.tables[l][y >> (l + 1) & MASK]"), ("for s in range(t, t + 10)", "for s in range(t + 1, t + 10)"), ("self.places[BURN_IN:]", "self.places[BURN_IN - 1:]"),
    ("return Agent(a.inst, x, r, t) if go else a._replace(look=None)", "return Agent(a.inst, x, r, t) if go else Agent(a.inst, a.x, a.f, t)"), ("THETA, W_STAG, BURN_IN = 0.015, 2.5", "THETA, W_STAG, BURN_IN = 0.015, 2.501"), ("say, a = \"MISMATCH\", a._replace(look=(two.x, two.claim))", "say, a = \"MISMATCH\", a._replace(look=(two.x, one.claim))")]]
def one(f):
    name, a, b = f
    with tempfile.TemporaryDirectory() as t:
        for n in ("engine2.py", "check2.py", "tapes2.py", "fixtures2.py", "test_rev2.py"): shutil.copy(n, t)
        s = open(f"{t}/{name}").read(); assert s.count(a) == 1, (s.count(a), a); open(f"{t}/{name}", "w").write(s.replace(a, b))
        return subprocess.run([sys.executable, "test_rev2.py", "1"], cwd=t, capture_output=True).returncode != 0, a
with ThreadPoolExecutor(4) as ex: res = list(ex.map(one, F))
for seen, a in res:
    if not seen: print("MISSED:", a)
print(sum(s for s, _ in res), "of", len(res), "planted faults seen")
