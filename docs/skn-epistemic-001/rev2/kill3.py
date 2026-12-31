"""Switch the rules of the way from approval to report off, one at a time: test_final.py has to notice. python3 kill3.py [START STOP]. The unchanged programs have to pass first."""
import shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
A, P, R = "approval", "path", "report"
F = [(A, "gate.py", "", ""), (P, "final.py", "", ""), (R, "report.py", "", ""),
     (A, "gate.py", 'if doc["approved_by"] != "Chad Holland"', "if False"), (A, "gate.py", 'if type(doc) is not dict or set(doc) != {"approved_by", "date", "files"}', "if False"), (A, "gate.py", "if len(dict(pairs)) != len(pairs)", "if False"),
     (A, "gate.py", 'set(doc["files"]) != set(FILES)', 'set(doc["files"]) < set(FILES)'), (A, "gate.py", "    if other: raise", "    if False: raise"), (A, "gate.py", "if not PLANNED <= day <=", "if False and not PLANNED <= day <="),
     (A, "gate.py", "if len(commits) != 1", "if len(commits) < 1"), (A, "gate.py", "if not re.fullmatch(REPOSITORY,", "if False and not re.fullmatch(REPOSITORY,"), (A, "gate.py", "if there.get(name) != ", "if False and there.get(name) != "), (A, "gate.py", '"origin/main"', '"main"'),
     (A, "beacon.py", "!= FQ12.one()", "== FQ12.zero()"), (A, "beacon.py", 'if chain_name() != CHAIN', "if False"), (A, "beacon.py", "// PERIOD + 2", "// PERIOD + 1"),
     (P, "final.py", "if r.trace != lines or got != (digest, first, team)", "if r.trace != lines"), (P, "final.py", '[(r.get("world"), r.get("seed")) for r in rows] != list(wanted)', '[r.get("world") for r in rows] != [w[0] for w in wanted]'),
     (P, "final.py", 'if set(r) != {"world", "seed", "tape"} | cells', "if not set(r) >= cells"), (P, "final.py", "if not math.isfinite(v) or not 0 <= v <= 1 or v.hex() != text", "if not 0 <= v <= 1.5"),
     (P, "final.py", '!= dict(head, body=hashlib.sha256(body).hexdigest())', "== {}"), (P, "final.py", "try: unseal((stage / name).read_bytes(), head, names[name])", "try: pass"), (P, "final.py", "if strange: raise", "if False: raise"), (P, "final.py", "if not z.eof or z.unused_data", "if not z.eof"), (P, "final.py", "if not z.eof or z.unused_data", "if z.unused_data"),
     (P, "final.py", 'if type(r["tape"]) is not str or not re.fullmatch("[0-9a-f]{64}", r["tape"])', "if False"), (P, "final.py", "t.write_bytes(raw); t.rename(path)", "path.write_bytes(raw)"), (P, "final.py", "stage.chmod(0o700)", "stage.chmod(0o755)"),
     (P, "release.py", 'if {f.name for f in stage.iterdir()} != ', "if False and "), (P, "release.py", "if other != rows[: replicate.FIRST_WORLDS]", "if [r['tape'] for r in other] != [r['tape'] for r in rows[: replicate.FIRST_WORLDS]]"),
     (P, "release.py", "replay(rows, wanted, workers); return", "return"), (P, "release.py", "if mine != row", 'if mine != row and row["world"] == 0'), (P, "report.py", 'release.replay(rows, [(r["world"], r["seed"]) for r in rows], a.workers); ', ""), (P, "release.py", 'open(a.out, "x"', 'open(a.out, "w"'), (P, "replicate.py", "if f.exists(): final.stop", "if False: final.stop"),
     (P, "report.py", 'if head != final.panel(head["signature"])', "if False"), (P, "report.py", "if hashlib.sha256(body).hexdigest() != content", "if False"), (P, "report.py", "if hashlib.sha256(raw).hexdigest() != locked[who]", "if not raw"),
     (R, "report.py", "if not list(x) == list(y) == list(range(size(env)))", "if False"), (R, "report.py", "if failed: print", "if False: print"), (R, "report.py", "null[0] <= 0 <= null[1]", "null[0] > 0"), (A, "gate.py", "if check: recorded(", "if False: recorded("), (A, "gate.py", "if abs(merged.timestamp() - time) > SECONDS", "if merged.timestamp() - time > SECONDS"), (A, "gate.py", 'if doc.get("url") != f"https://github.com/holland202/skn-v1-/pull/{number}"', "if False"),
     (A, "gate.py", "day.date() < max(PLANNED, ", "day.date() < max(datetime.date.min, "), (A, "gate.py", 'datetime.date.fromisoformat(json.loads((HERE / "APPROVAL.json").read_text())["date"])', "PLANNED"), (A, "gate.py", " or day > datetime.datetime.now(datetime.timezone.utc)", ""),
     (A, "gate.py", 'if not m: raise ValueError("the lock commit', 'if False: raise ValueError("the lock commit'),
     (R, "report.py", "type(v) is not type(w) or v != w or ", ""), (R, "report.py", "x is not None and not abs(x - y) <= 1e-9", "False"), (R, "report.py", "if set(other) != set(mine)", "if False"), (R, "contrasts.py", '"Q4": ("CHANGING", "RV", "HV")', '"Q4": ("CHANGING", "HV", "RV")'), (R, "contrasts.py", '"FIRST", "TEAM"', '"TEAM", "FIRST"'),
     (R, "contrasts.py", "if low > MARGIN", "if low >= MARGIN"), (R, "contrasts.py", "if -MARGIN < low and high < MARGIN", "if -MARGIN <= low and high <= MARGIN")]


def one(f):
    part, name, a, b = f
    with tempfile.TemporaryDirectory() as t:
        for p in Path(__file__).resolve().parent.glob("*.py"): shutil.copy(p, t)
        shutil.copy(Path(__file__).resolve().parent / "PLAN-REV2.md", t); shutil.copytree(Path(__file__).resolve().parent / "independent", f"{t}/independent")
        s = open(f"{t}/{name}").read(); assert a in s, a; open(f"{t}/{name}", "w").write(s.replace(a, b, 1) if a else s)
        r = subprocess.run([sys.executable, "test_final.py", part], cwd=t, capture_output=True, text=True); last = (r.stderr.strip().split("\n") or [""])[-1][:90]
    return (("control passes" if not r.returncode else "CONTROL FAILED") if not a else "seen  " if r.returncode else "MISSED") + f" {name}: {a[:70]} | {last}"


if __name__ == "__main__":
    lo, hi = map(int, sys.argv[1:3] or (0, len(F)))
    with ThreadPoolExecutor(4) as ex: out = list(ex.map(one, F[lo:hi]))
    print("\n".join(out)); print(f"{sum(o.startswith('seen') for o in out)} of {sum(not o.startswith('control') and not o.startswith('CONTROL') for o in out)} noticed", flush=True)
