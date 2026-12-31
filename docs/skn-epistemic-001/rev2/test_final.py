"""Rehearsal of the final run on constructed worlds, and of the report on invented numbers. No study seed, no mean of a real run is shown. python3 test_final.py"""
import contextlib, hashlib, io, json, random, shutil, sys, tempfile
from pathlib import Path

import contrasts as c
import final
import fixtures2
import report

SIG = "ab" * 48; GOOD = {"round": 7, "signature": SIG, "randomness": hashlib.sha256(bytes.fromhex(SIG)).hexdigest()}
FILES = ["engine2.py", "check2.py", "tapes2.py", "contrasts.py", "interval2.py", "report.py", "final.py"]


def attempt(folder, pulse, out):
    text = io.StringIO(); sys.argv = ["final.py", "--pulse", str(pulse), "--out", str(out)]
    try:
        with contextlib.redirect_stdout(text): final.main()
        return "finished"
    except SystemExit as stop: return str(stop)
    except RuntimeError as wrong: return str(wrong)


def run():
    final.WORLDS, final.CURVE_WORLDS, final.CHUNK = 6, 2, 3; final.tapes2.make_tape = lambda seed: fixtures2.toy(str(seed % 3)); t = Path(tempfile.mkdtemp()); final.HERE = t; (t / "forecasts").mkdir()
    for f in FILES: shutil.copy(f, t)
    for who in ("claude", "chatgpt", "gemini"): (t / "forecasts" / f"{who}.json").write_text("{}")
    names = FILES + ["PLAN-REV2.md"] + [f"forecasts/{w}.json" for w in ("claude", "chatgpt", "gemini")]
    def lock(drop=None, status="**Status: APPROVED by Chad Holland on 2027-01-01**"):
        (t / "PLAN-REV2.md").write_text(status + "\n"); (t / "LOCK.json").write_text(json.dumps({"round": 7, "files": {n: final.sha(t / n) for n in names if n != drop}}))
    P = t / "pulse.json"; P.write_text(json.dumps(GOOD)); lock(status="**Status: PROPOSED**"); assert "not approved" in attempt(t, P, t / "o")
    lock(drop="forecasts/gemini.json"); assert "incomplete" in attempt(t, P, t / "o")
    lock(); (t / "forecasts/gemini.json").write_text("{ }"); assert "not the locked file" in attempt(t, P, t / "o"); (t / "forecasts/gemini.json").write_text("{}")
    P.write_text(json.dumps({**GOOD, "round": 8})); assert "not the round" in attempt(t, P, t / "o"); P.write_text(json.dumps({**GOOD, "randomness": "0" * 64})); assert "does not fit" in attempt(t, P, t / "o"); P.write_text(json.dumps(GOOD))
    assert not (t / "o").exists() and attempt(t, P, t / "a") == "finished"; first = {f.name: f.read_bytes() for f in sorted((t / "a").iterdir())}; assert len(first) == 2
    (t / "a" / "worlds_0003.jsonl").unlink(); assert attempt(t, P, t / "a") == "finished" and {f.name: f.read_bytes() for f in sorted((t / "a").iterdir())} == first          # an interrupted run gives the same bytes
    kept = final.check2.expected; final.check2.expected = lambda *a: (lambda o: (o[0], o[1], o[2], o[3] + 1e-16 if o[3] < 1e-3 else o[3] * (1 + 3e-16)))(kept(*a)); assert "two programs differ" in attempt(t, P, t / "b"); final.check2.expected = kept
    (t / "a" / "worlds_0003.jsonl").unlink()
    try: report.load(t / "a", 6, 3); raise AssertionError
    except SystemExit as stop: assert "not all worlds" in str(stop)
    s = final.seeds("0" * 64, 4000); assert len(set(s)) == 4000 and min(s) > 10 ** 12 and s != final.seeds("1" + "0" * 63, 4000)


def invented():
    r = random.Random(1); shift = {"FAULTY HV": 0.02, "FAULTY RV": 0.02, "FAULTY HC": 0.0260, "FAULTY HT": 0.05, "CHANGING RV": -0.03, "BOTH HA": 0.001, "RATE00 HV": 0.03}; rows = []
    for j in range(4000):
        level = r.gauss(0.6, 0.02); row = {"world": j, "seed": j}
        for env in ("FAULTY", "CHANGING", "BOTH") + (("RATE00", "RATE01", "RATE06", "RATE12") if j < 1000 else ()):
            for arm in final.e.ARMS: row[f"{env} {arm}"] = ["", *((level + shift.get(f"{env} {arm}", 0) + r.gauss(0, 0.01)).hex() for _ in range(2))]
        rows.append(row)
    want = {"Q1": "NO RELEVANT DIFFERENCE", "Q2": "BETTER", "Q3": "NO RELEVANT DIFFERENCE", "Q4": "WORSE", "Q5": "UNDECIDED", "Q6": "WORSE", "Q7": "NO RELEVANT DIFFERENCE"}
    got = {k: v[2] for k, v in report.primary(rows).items()}; assert got == {f"{q} {m}": w for q, w in want.items() for m in c.MEASURES}, got
    assert [ok for _, _, ok in report.controls(rows)] == [True, True]
    for row in rows[:1000]: row["RATE00 HV"] = row["RATE00 RV"]
    assert [ok for _, _, ok in report.controls(rows)] == [True, False] and c.verdict(None) == "NO INTERVAL"
    folder = Path(tempfile.mkdtemp())
    for k in range(0, 4000, 50): (folder / f"worlds_{k:04d}.jsonl").write_text("".join(json.dumps(x) + "\n" for x in rows[k:k + 50]))
    text = io.StringIO(); sys.argv = ["report.py", "--in", str(folder)]
    with contextlib.redirect_stdout(text): report.main()
    assert text.getvalue().count("Q") == 14 and "FAILED" in text.getvalue()


if __name__ == "__main__": run(); invented(); print("rehearsal: 6 refusals, one interrupted run with the same bytes, one planted disagreement stopped, four kinds of verdict and both controls: as expected")
