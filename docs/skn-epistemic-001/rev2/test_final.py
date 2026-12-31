"""Rehearsal of the whole way from approval to report: a repository of its own in a temporary folder, constructed worlds, invented numbers. The random number is a real, old one (drand quicknet, round 1000), so
its signature is really checked. No study seed, and no mean of a real run is shown. python3 test_final.py [approval|path|report]"""
import contextlib, datetime, hashlib, io, json, os, random, shutil, subprocess, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import beacon, contrasts as c, final, fixtures2, gate, plan_scorer, release, replicate, report

HERE = Path(__file__).resolve().parent
OLD = "b44679b9a59af2ec876b1a6b1ad52ea9b1615fc3982b19576350f93447cb1125e342b73a8dd2bacbe47e4b6b63ed5e39"          # round 1000, 2023
OLD_TIME = beacon.START + 2994 - 1800                                                                          # a lock at this time leads to round 1000
STAND_IN = "import check2\ndef results(tape, world, arm):\n    _, sha, first, team = check2.expected(tape, world, arm)\n    return sha, first, team\n"
DAY = str(datetime.datetime.fromtimestamp(OLD_TIME, datetime.timezone.utc).date())                              # the plan and the approval of this rehearsal are as old as its random number
PROGRAMS = [n for n in gate.FILES if n.endswith(".py") and "/" not in n]


def refused(call, *words):
    """The call has to end with an error that names all these words. Returns True so that the tests can count."""
    text = io.StringIO()
    try:
        with contextlib.redirect_stdout(text): call()
    except (ValueError, SystemExit, RuntimeError) as why:
        assert all(w in str(why) for w in words), (words, str(why)); return True
    raise AssertionError(f"accepted: {words}")


def quiet(call):
    text = io.StringIO()
    with contextlib.redirect_stdout(text): call()
    return text.getvalue()


def git(folder, *words, when=OLD_TIME):
    stamp = f"{when} +0000"; env = dict(os.environ, GIT_AUTHOR_DATE=stamp, GIT_COMMITTER_DATE=stamp, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t")
    return subprocess.run(["git", "-C", str(folder), "-c", "init.defaultBranch=main", *words], env=env, check=True, capture_output=True, text=True).stdout.strip()


def record(here, seconds=0, **other):
    doc = {"source": gate.SOURCE, "read_at": "", "url": "https://github.com/holland202/skn-v1-/pull/7", "merged_at": datetime.datetime.fromtimestamp(OLD_TIME + seconds, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), **other}
    (here / "MERGE-RECORD.json").write_text(json.dumps(doc))


def place(root, change=None, twice=False, title="Merge pull request #7 from holland202/approval", when=OLD_TIME):
    """A repository like skn-v1-: the plan on main, then the approval on a branch, merged. Returns the folder of the plan."""
    here = root / "docs" / "rev2"; (here / "independent").mkdir(parents=True); (here / "forecasts").mkdir()
    for n in PROGRAMS: shutil.copy(HERE / n, here / n)
    (here / "PLAN-REV2.md").write_text("**Status: APPROVED by Chad Holland on 2026-99-99** NOT APPROVED\n"); (here / "independent/reference.py").write_text("# stand-in\n"); (here / "independent/endpoints.py").write_text(STAND_IN); (here / "independent/scorer.py").write_text("from plan_scorer import answers\n")
    guess = json.dumps({"answers": {f"{q} {m}": [0.0, "UNDECIDED"] for q in c.QUESTIONS for m in c.MEASURES}}); (here / "forecasts/claude.json").write_text(guess); (here / "forecasts/gemini.json").write_text(guess)
    (here / "forecasts/COMMITMENTS.json").write_text(json.dumps({"sha256": {w: hashlib.sha256(guess.encode()).hexdigest() for w in report.WHO}}))
    git(root, "init", "-q"); git(root, "remote", "add", "origin", "https://github.com/holland202/skn-v1-.git"); git(root, "add", "-A"); git(root, "commit", "-qm", "plan", when=OLD_TIME - 900)
    gate.HERE = here; (here / "APPROVAL.json").write_text(gate.draft(DAY))
    if change: change(here)
    git(root, "checkout", "-qb", "approval"); git(root, "add", "-A"); git(root, "commit", "-qm", "approval", when=OLD_TIME - 600); git(root, "checkout", "-q", "main"); git(root, "merge", "-q", "--no-ff", "-m", title, "approval", when=when); record(here)
    if twice: (here / "APPROVAL.json").write_text((here / "APPROVAL.json").read_text() + " "); git(root, "commit", "-qam", "again", when=OLD_TIME + 5)
    git(root, "update-ref", "refs/remotes/origin/main", "main"); return here


def small():
    """Six worlds instead of 4,000, and constructed ones."""
    final.WORLDS, final.CURVE_WORLDS, final.CHUNK, replicate.FIRST_WORLDS = 6, 2, 3, 2; final.tapes2.make_tape = lambda seed: fixtures2.toy(str(seed % 5))


MEMORY = {}


def remembered(a):
    """After every world has really been run again once, the later rehearsals take the result from here, to save time."""
    return MEMORY[a]


def approve():
    """Approval, lock, GitHub's record and the random number."""
    n = 0; T = Path(tempfile.mkdtemp())
    planned, gate.PLANNED = gate.PLANNED, datetime.date.fromisoformat(DAY)
    # ---- approval
    here = place(T / "ok"); assert len(gate.approval()) == 64; good = (here / "APPROVAL.json").read_text(); doc = json.loads(good)
    def bad(text, *words):
        (here / "APPROVAL.json").write_text(text if type(text) is str else json.dumps(text))
        try: return refused(gate.approval, *words)
        finally: (here / "APPROVAL.json").write_text(good)
    for day in ("2026-99-99", "2026-02-30", "0000-99-99", "20261231", "2020-01-01", "9999-12-31", None): n += bad({**doc, "date": day}, "date")
    n += bad({**doc, "approved_by": "Claude"}, "somebody else") + bad({**doc, "status": "NOT APPROVED"}, "other fields") + bad(good.replace('"date"', '"date": "2026-12-31", "date"', 1), "twice") + bad("**Status: APPROVED by Chad Holland on 2026-12-31**", "cannot be read")
    for name in gate.FILES: n += bad({**doc, "files": {k: v for k, v in doc["files"].items() if k != name}}, "other files") + bad({**doc, "files": {**doc["files"], name: "0" * 64}}, "not the approved version", name)
    n += bad({**doc, "files": {**doc["files"], "extra": "0" * 64}}, "other files") + bad({**doc, "files": {"extra": "0" * 64}}, "other files")
    # ---- lock
    commit, when = gate.lock(); assert when == OLD_TIME and commit == git(T / "ok", "rev-parse", "main") and beacon.round_after(when) == 1000 and beacon.published(1000) > when + 1800 >= beacon.published(999)
    place(T / "twice", twice=True); n += refused(gate.lock, "2 commits")
    other = place(T / "moved"); (other / "engine2.py").write_text((other / "engine2.py").read_text() + "\n"); (other / "APPROVAL.json").write_text(gate.draft(DAY)); assert gate.approval(); n += refused(gate.lock, "not the file of the lock commit")
    git(T / "moved", "remote", "set-url", "origin", "https://github.com/somebody/skn-v1-.git"); n += refused(gate.lock, "not a clone")
    late = place(T / "late", change=lambda here: (here / "engine2.py").write_text("# not the approved engine\n")); (late / "engine2.py").write_bytes((HERE / "engine2.py").read_bytes()); assert gate.approval(); n += refused(gate.lock, "engine2.py is not the file of the lock commit")          # approved here, but main holds something else
    place(T / "only here"); git(T / "only here", "update-ref", "refs/remotes/origin/main", "main~1"); n += refused(gate.lock, "0 commits")
    # ---- GitHub's record of the merge, and the time of the lock
    gate.HERE = here; good_record = (here / "MERGE-RECORD.json").read_text()
    for change in (dict(seconds=60), dict(seconds=-60), dict(url="https://github.com/holland202/skn-v1-/pull/8"), dict(source="somewhere"), dict(merged_at=None), dict(merged_at="yesterday")): record(here, **change); n += refused(gate.lock, "record" if "seconds" in change else "MERGE-RECORD.json")
    (here / "MERGE-RECORD.json").unlink(); n += refused(gate.lock, "there is no MERGE-RECORD.json"); (here / "MERGE-RECORD.json").write_text(good_record); assert gate.lock() == (commit, when)
    gate.PLANNED = planned; n += refused(gate.lock, "older than the plan"); gate.PLANNED = datetime.date.fromisoformat(DAY)                         # a merge time from before the plan, whatever the record says
    place(T / "direct", title="approval"); n += refused(gate.lock, "not the merge of a pull request"); place(T / "early", when=OLD_TIME - 86400 * 2); gate.PLANNED -= datetime.timedelta(9); n += refused(gate.lock, "older than the plan or the approval"); gate.PLANNED += datetime.timedelta(9); place(T / "future", when=int(datetime.datetime.now().timestamp()) + 86400); n += refused(gate.lock, "in the future")
    # ---- random number
    for number, sig in ((1001, OLD), (999, OLD), (1000, OLD[:-1] + "8"), (1000, "c0" + "0" * 94), (1000, OLD.upper()), (True, OLD), (0, OLD)): n += refused(lambda: beacon.randomness(number, sig))
    assert beacon.chain_name() == beacon.CHAIN; key = beacon.KEY; beacon.KEY = "0" + key[1:]; n += refused(lambda: beacon.randomness(1000, OLD), "BEACON_KEY"); beacon.KEY = key
    return n


def path():
    """From the first world to the report."""
    n = 0; small(); T = Path(tempfile.mkdtemp()); gate.PLANNED = datetime.date.fromisoformat(DAY); here = place(T / "ok"); good = (here / "APPROVAL.json").read_text()
    stage = T / "stage"; args = ["--signature", OLD, "--stage", str(stage), "--workers", "3"]
    (here / "APPROVAL.json").unlink(); n += refused(lambda: final.main(args), "no APPROVAL.json"); assert not stage.exists(); (here / "APPROVAL.json").write_text(good)
    n += refused(lambda: final.main(["--signature", OLD[:-1] + "8", *args[2:]]), "STOPPED"); assert not stage.exists()
    said = quiet(lambda: final.main(args)); first = {f.name: f.read_bytes() for f in stage.iterdir()}; assert set(first) == {"worlds_0000.sealed", "worlds_0003.sealed"} and "0x" not in said and b"FAULTY HV" not in b"".join(first.values()) and stage.stat().st_mode & 0o777 == 0o700
    (stage / "worlds_0003.sealed").unlink(); quiet(lambda: final.main(args)); assert {f.name: f.read_bytes() for f in stage.iterdir()} == first                      # an interrupted run gives the same bytes
    (stage / "worlds_0000.part").write_bytes(b"half"); (stage / "worlds_0000.sealed").unlink(); quiet(lambda: final.main(args)); assert {f.name: f.read_bytes() for f in stage.iterdir()} == first
    (stage / "worlds_0000.sealed").unlink(); (stage / "worlds_0003.sealed").write_bytes(b"broken"); n += refused(lambda: final.main(args), "worlds_0003"); assert not (stage / "worlds_0000.sealed").exists()          # everything is checked before new work begins
    [(stage / k).write_bytes(v) for k, v in first.items()]; (stage / "notes.txt").write_text("x"); n += refused(lambda: final.main(args), "something else"); (stage / "notes.txt").unlink()
    kept = final.check2.expected; final.check2.expected = lambda *a: (lambda o: (o[0], o[1], o[2], o[3] * (1 + 3e-16)))(kept(*a)); n += refused(lambda: final.main([*args[:3], str(T / "wrong"), *args[4:]]), "two programs differ"); final.check2.expected = kept
    # ---- packed files: every change has to stop a restart and a release
    out = T / "RESULTS.jsonl"; go = ["--signature", OLD, "--stage", str(stage), "--out", str(out), "--workers", "3"]
    n += refused(lambda: release.main(go), "exactly the packed files")                                               # the independent run is missing
    quiet(lambda: replicate.main(args)); n += refused(lambda: replicate.main(args), "there already")
    head = final.panel(OLD); name, wanted = final.chunks(head["randomness"])[1]; rows = final.unseal(first[name], head, wanted)
    def swap(new, target=name, restart=True):
        f = stage / target; old = f.read_bytes(); f.write_bytes(new)
        try: return refused(lambda: release.main(go), "nothing is released") + (refused(lambda: final.main(args), target) if restart else 0)
        finally: f.write_bytes(old); assert not out.exists()
    cell = "FAULTY HV"; other = lambda **k: [dict(rows[0], **k), *rows[1:]]
    for r in ([], rows[:2], rows + rows[:1], [rows[0], rows[0], rows[2]], [rows[1], rows[0], rows[2]], other(seed=rows[1]["seed"]), other(world=1), other(world=True), [{k: v for k, v in rows[0].items() if k != cell}, *rows[1:]], other(extra=1),
              *(other(**{cell: ["a" * 64, v, "0x1.0p-1"]}) for v in ("nan", "inf", "-0x1.0p-1", "0x1.8p+0", "0.5")), other(**{cell: ["bad", "0x1.0000000000000p-1", "0x1.0000000000000p-1"]}), other(**{cell: ["a" * 64, "0x1.0000000000000p-1"]})): n += swap(final.seal(head, r))
    n += swap(final.seal(dict(head, lock="0" * 40), rows)) + swap(final.seal(dict(head, randomness="0" * 64), rows)) + swap(first[name][:-3]) + swap(first[name] + b"extra") + swap(first["worlds_0000.sealed"])
    n += swap(final.seal(head, other(tape="0" * 64)), restart=False) + swap(final.seal(head, other(tape=None))) + swap(final.seal(head, other(tape="")))
    half = "0x1.0000000000000p-1"; quiet(lambda: release.open_all(OLD, stage, 3)); everything = [w for _, part in final.chunks(head["randomness"]) for w in part]
    with ProcessPoolExecutor(3) as pool: MEMORY.update(zip(everything, pool.map(release.again, everything)))
    release.again = remembered
    for i in range(3): n += swap(final.seal(head, [dict(r, **{cell: [r[cell][0], half, half]}) if i == k else r for k, r in enumerate(rows)]), restart=False)                                        # ChatGPT's case: any world changed and packed again
    top = replicate.head(head); mine = final.unseal((stage / "independent.sealed").read_bytes(), top, final.chunks(head["randomness"])[0][1][:2])
    for k in range(3): n += swap(final.seal(top, [mine[0], dict(mine[1], **{cell: [("b" * 64, half, half)[k] if i == k else v for i, v in enumerate(mine[1][cell])]})]), "independent.sealed", restart=False)
    n += swap(final.seal(head, mine), "independent.sealed", restart=False) + swap(final.seal(top, mine[:1]), "independent.sealed", restart=False)
    (stage / "worlds_0006.sealed").write_bytes(first[name]); n += refused(lambda: release.main(go), "exactly the packed files"); (stage / "worlds_0006.sealed").unlink()
    assert "RELEASED: 6 worlds" in quiet(lambda: release.main(go)); done = out.read_bytes(); n += refused(lambda: release.main(go), "exists already"); assert out.read_bytes() == done
    h, r = report.load(out); assert h == head and len(r) == 6
    out.write_bytes(done.replace(b'"world": 0', b'"world": 9')); n += refused(lambda: report.load(out), "changed after the release"); out.write_bytes(done.replace(b'"round": 1000', b'"round": 1001')); n += refused(lambda: report.load(out), "another approval"); out.write_bytes(done)
    for i in (0, 3, 5):                                                                                               # a results file that release.py never wrote, with matching fingerprints
        lines = done.split(b"\n", 1)[1].decode().splitlines(); row = json.loads(lines[i]); row[cell][1] = half; lines[i] = json.dumps(row, sort_keys=True); body = "".join(x + "\n" for x in lines)
        fake = T / f"fake{i}"; fake.write_text(json.dumps(dict(head, body=hashlib.sha256(body.encode()).hexdigest()), sort_keys=True) + "\n" + body); assert report.load(fake); n += refused(lambda: report.main(["--in", str(fake)]), f"world {i} run again")
    g = report.forecasts(here / "forecasts"); assert g["Claude"] and g["ChatGPT"] is None and g["Gemini"]
    (here / "forecasts/chatgpt.json").write_text(json.dumps({"answers": g["Claude"]}) + " "); assert report.forecasts(here / "forecasts")["ChatGPT"] is None                    # a guess that is not the locked one
    s = final.seeds("0" * 64, 4000); assert len(set(s)) == 4000 and min(s) > 10 ** 12 and s != final.seeds("1" + "0" * 63, 4000)
    return n


def invented():
    real = report.interval
    r = random.Random(1); shift = {"FAULTY HV": 0.02, "FAULTY RV": 0.02, "FAULTY HC": 0.0260, "FAULTY HT": 0.05, "CHANGING RV": -0.03, "BOTH HA": 0.001, "RATE00 HV": 0.03}; extra = {("BOTH HA", "TEAM"): 0.02, ("CHANGING HC", "TEAM"): -0.02}; rows = []; R = "0" * 64
    for j in range(4000):
        level = r.gauss(0.6, 0.02); rows.append({"world": j, "seed": j, "tape": "", **{f"{env} {arm}": ["", *((level + shift.get(f"{env} {arm}", 0) + extra.get((f"{env} {arm}", k), 0) + r.gauss(0, 0.01)).hex() for k in c.MEASURES)] for env in final.envs(j) for arm in final.e.ARMS}})
    want = {"Q1": "NO RELEVANT DIFFERENCE", "Q2": "BETTER", "Q3": "NO RELEVANT DIFFERENCE", "Q4": "WORSE", "Q5": "UNDECIDED", "Q6": "WORSE", "Q7": "NO RELEVANT DIFFERENCE"}
    got = {k: v[2] for k, v in report.primary(rows).items()}; assert got == (wanted := {f"{q} {m}": w for q, w in want.items() for m in c.MEASURES} | {"Q1 TEAM": "BETTER", "Q7 TEAM": "WORSE"}), got
    assert [ok for _, _, ok in report.controls(rows, R)] == [True, True]
    sys.path.insert(0, str(HERE / "independent")); own = (HERE / "independent/scorer.py").is_file()
    if not own: sys.modules["scorer"] = plan_scorer                                                                  # until ChatGPT's is there
    import scorer; right = scorer.answers; checks, ours = report.controls(rows, R), report.primary(rows); report.second_opinions(rows, R, checks, ours); n = 0
    for k, v in (("Q3 TEAM", lambda a: [-a[1], -a[0], a[2]]), ("Q2 FIRST", lambda a: [*a[:2], "WORSE"]), ("Q4 FIRST", lambda a: [None, None, a[2]]), ("null control", lambda a: [*a[:2], False]), ("positive control", lambda a: [a[0] + 1e-6, *a[1:]])):
        scorer.answers = lambda rows, R: (lambda o: {**o, k: v(o[k])})(right(rows, R)); n += refused(lambda: report.second_opinions(rows, R, checks, ours), "disagrees about", k)
    scorer.answers = lambda rows, R: {k: v for k, v in right(rows, R).items() if k != "Q1 TEAM"}; n += refused(lambda: report.second_opinions(rows, R, checks, ours), "other answers"); scorer.answers = right
    missing = [dict(x) for x in rows]; del missing[7]; n += refused(lambda: report.difference(missing, "FAULTY", "HV", "HA", "FIRST"), "not every world")                 # ChatGPT's case: rows of different worlds are never paired
    m = c.MARGIN; assert [c.verdict(b) for b in (None, (m, 1), (-1, -m), (-m, 0), (0, m), (-m, m), (m + 1e-12, 1), (-1, -m - 1e-12), (-m + 1e-12, m - 1e-12))] == ["NO INTERVAL"] + ["UNDECIDED"] * 5 + ["BETTER", "WORSE", "NO RELEVANT DIFFERENCE"]
    head = dict(signature="", randomness=R, lock="", round=0); report.load = lambda path: (head, rows); report.release.replay = lambda *a: None; report.forecasts = lambda folder: {"Claude": {k: [0.01, w] for k, w in wanted.items()}, "ChatGPT": None, "Gemini": None}
    text = quiet(lambda: report.main(["--in", "x"])); assert text.index("CONTROLS") < text.index("PRIMARY: ") and "Claude 14, ChatGPT not opened" in text and "NOT QUALIFIED" not in text
    for x in rows[:1000]: x["RATE00 HV"] = x["RATE00 RV"]
    text = quiet(lambda: report.main(["--in", "x"])); assert text.index("THIS PANEL IS NOT QUALIFIED: positive control") < text.index("PRIMARY (NOT QUALIFIED)")
    report.interval = lambda *a, **k: None; report.second_opinions = lambda *a: None; assert plan_scorer.interval([1.0] * 1000 + [-1.0] * 1000, 0.01) == (None, None) == (lambda b: b or (None, None))(real([1.0] * 1000 + [-1.0] * 1000, worlds=2000, alpha=0.01)) and plan_scorer.word(None, None) == "NO INTERVAL"; text = quiet(lambda: report.main(["--in", "x"])); assert text.count("[no interval]") == 16 and "never a win" in text and "BETTER" not in text.split("PRIMARY")[1].replace("Claude +0.0100 BETTER", "")
    return n


if __name__ == "__main__":
    part = (sys.argv[1:] or ["all"])[0]
    if part in ("all", "report"): print(f"report on invented numbers: verdicts at and beside the margin, both controls, a failed one, no interval, and worlds that do not match, second scorers that disagree ({invented()} refusals): as expected")
    if part in ("all", "approval"): print(f"approval, lock, record and random number: {approve()} refusals and one clean way through: as expected")
    if part in ("all", "path"): print(f"from the first world to the report: {path()} refusals and one clean way through: as expected")
