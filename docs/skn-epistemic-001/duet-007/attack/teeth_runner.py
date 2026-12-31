"""Does each check of version 7 do something? One check at a time is taken out, and then at least one fault has to get through.
usage: python teeth_runner.py ENGINE_FOLDER (version 7)"""
import os, shutil, subprocess, sys, tempfile
here, src = os.path.dirname(os.path.abspath(__file__)), sys.argv[1]
OUT = [
    ("the settings are not compared with Revision 1", "run_dev.py", """    wrong += ["settings"] * (saved.get("config") != pinned)\n""", ""),
    ("the row is not compared with the rebuilt row", "run_dev.py", """ + ["row " + k for k in skn_audit.wrong_fields(row, goal)]""", ""),
    ("the stored fields are not compared", "run_dev.py", """skn_audit.wrong_fields(saved, meta["record"]) + ["row " + k for k in skn_audit.wrong_fields(row, goal)]""", "[]"),
    ("extra and missing names are not noticed", "skn_audit.py", "k for k in set(saved) | set(record) if k not in saved or k not in record or", "k for k in set(saved) & set(record) if"),
    ("the file is not read back", "run_dev.py", "wrong = skn_audit.check_file(a.out, [(s, arm, sha) for (s, arm, _), (_, sha) in zip(jobs, done)])", "wrong = []"),
    ("the number of rows is not compared", "skn_audit.py", "    if len(lines) != len(expected):", "    if False:"),
    ("only the row's own checksum is looked at", "skn_audit.py", "elif stamp.decode() != sha:", "elif False:"),
]
bad = 0
for name, file, a, b in [("nothing taken out", "run_dev.py", "", "")] + OUT:
    d = tempfile.mkdtemp(); work = os.path.join(d, "e"); shutil.copytree(src, work)
    p = os.path.join(work, file); s = open(p).read()
    if a and s.count(a) != 1: sys.exit(f"anchor {name}: {s.count(a)}")
    open(p, "w").write(s.replace(a, b) if a else s)
    r = subprocess.run([sys.executable, os.path.join(here, "attack_runner.py")], env=dict(os.environ, PYTHONPATH=work, PYTHONDONTWRITEBYTECODE="1"), capture_output=True, text=True)
    got = [ln[12:47].strip() for ln in r.stdout.splitlines() if ln.startswith("GOT THROUGH")]
    if not r.stdout.strip().endswith("faults got through"): sys.exit(f"{name}: {r.stderr[-600:]}")
    good = bool(got) == bool(a); bad += not good
    print("ok  " if good else "FAIL", f"{name}: {len(got)} got through", "(" + "; ".join(got[:4]) + ")" if got else "")
    shutil.rmtree(d)
sys.exit(bad)
