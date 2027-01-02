"""Faults planted in a copy of independent/scorer.py: the rehearsal of the report has to refuse each. python3 kill_scorer.py REV2"""
import pathlib, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
R = pathlib.Path(sys.argv[1]).resolve()
F = [("", ""), ('("FAULTY", "RV", "HV")', '("FAULTY", "HV", "RV")'), ('("CHANGING", "HC", "HV")', '("FAULTY", "HC", "HV")'), ('("FIRST", "TEAM")', '("TEAM", "FIRST")'), ("[:-1]))", "))[:-1]"), ("0.9 / distance", "0.5 / distance"),
     ("0.01 / 14", "0.01"), ("if low > 0.005", "if low > 0.02"), ("null[j] *= -1", "pass"), ("c > 0]", "c > 1]"), ("range(52)", "range(20)"), ("(0.25 + past) / count", "(0.25 + past) / (count + 1)")]
def one(f):
    with tempfile.TemporaryDirectory() as t:
        shutil.copytree(R, t + "/r", ignore=shutil.ignore_patterns("__pycache__")); p = pathlib.Path(t + "/r/independent/scorer.py"); s = p.read_text(); assert f[0] in s, f; p.write_text(s.replace(*f, 1) if f[0] else s)
        x = subprocess.run([sys.executable, "test_final.py", "report"], cwd=t + "/r", capture_output=True, text=True)
    return ("control passes" if not x.returncode else "CONTROL FAILED") if not f[0] else ("seen   " if x.returncode else "MISSED ") + f"{f[0]} -> {f[1]} | " + (x.stderr.strip().split("\n") or [""])[-1][:80]
with ThreadPoolExecutor(4) as ex: print("\n".join(ex.map(one, F)))
