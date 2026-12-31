"""May the final run start, and from which lock? (PLAN section 8)   python3 gate.py  |  python3 gate.py --draft DATE

Approval is a file, APPROVAL.json, and no sentence in a text: Chad Holland's name, a date, and the SHA-256 of every file in FILES, no more and no fewer. The lock is the one commit on main of
skn-v1- that brought this file in, and its time is GitHub's time of the merge. Both are read from the history of the repository, so nobody can hand in a lock of their own."""
import datetime
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPOSITORY, BRANCH = r"(https://github\.com/|git@github\.com:)holland202/skn-v1-(\.git)?/?", "origin/main"
FILES = ("PLAN-REV2.md", "tapes2.py", "engine2.py", "check2.py", "contrasts.py", "interval2.py", "beacon.py", "gate.py", "final.py", "replicate.py", "release.py", "report.py",
         "independent/reference.py", "independent/endpoints.py", "forecasts/COMMITMENTS.json")
PLANNED = datetime.date(2026, 12, 31)


def digest(name): return hashlib.sha256((HERE / name).read_bytes()).hexdigest()


def unique(pairs):
    if len(dict(pairs)) != len(pairs): raise ValueError("a JSON key twice")
    return dict(pairs)


def approval():
    """SHA-256 of the approval. ValueError says why there is none."""
    path = HERE / "APPROVAL.json"
    if not path.is_file(): raise ValueError("there is no APPROVAL.json")
    raw = path.read_bytes()
    try: doc = json.loads(raw.decode("utf8"), object_pairs_hook=unique)
    except (UnicodeDecodeError, json.JSONDecodeError): raise ValueError("APPROVAL.json cannot be read") from None
    if type(doc) is not dict or set(doc) != {"approved_by", "date", "files"}: raise ValueError("APPROVAL.json has other fields than approved_by, date and files")
    if doc["approved_by"] != "Chad Holland": raise ValueError("approved by somebody else")
    if type(doc["date"]) is not str or not re.fullmatch(r"\d{4}-\d\d-\d\d", doc["date"], re.ASCII): raise ValueError("the date is not written as YYYY-MM-DD")
    try: day = datetime.date.fromisoformat(doc["date"])
    except ValueError: raise ValueError("the date does not exist") from None
    if not PLANNED <= day <= datetime.datetime.now(datetime.timezone.utc).date(): raise ValueError("the date is before the plan or after today (UTC)")
    lost = [n for n in FILES if not (HERE / n).is_file()]
    if lost: raise ValueError(f"missing: {', '.join(lost)}")
    if type(doc["files"]) is not dict or set(doc["files"]) != set(FILES): raise ValueError("the approval names other files than the plan does")
    other = [n for n in FILES if doc["files"][n] != digest(n)]
    if other: raise ValueError(f"not the approved version: {', '.join(other)}")
    return hashlib.sha256(raw).hexdigest()


def git(*words):
    r = subprocess.run(["git", "-C", str(HERE), *words], capture_output=True)
    if r.returncode: raise ValueError(f"git {words[0]}: {r.stderr.decode(errors='replace').strip()[:200]}")
    return r.stdout


def lock():
    """(commit, time in UTC seconds) of the one commit on main that brought the approval in. The approved files there are the ones in this folder."""
    if not re.fullmatch(REPOSITORY, git("remote", "get-url", "origin").decode().strip()): raise ValueError("this is not a clone of holland202/skn-v1-")
    if git("rev-parse", "--is-shallow-repository").strip() != b"false": raise ValueError("the clone lacks the history, git fetch --unshallow first")
    commits = git("log", "--first-parent", "--format=%H %ct", BRANCH, "--", "APPROVAL.json").decode().split("\n")[:-1]
    if len(commits) != 1: raise ValueError(f"main holds {len(commits)} commits that touch APPROVAL.json, exactly one is allowed")
    commit, time = commits[0].split()
    there = dict(reversed(line.split(" blob ")[1].split("\t")) for line in git("ls-tree", "-r", commit, "--", ".").decode().splitlines() if " blob " in line)
    if git("cat-file", "blob", there.get("APPROVAL.json", "none")) != (HERE / "APPROVAL.json").read_bytes(): raise ValueError("APPROVAL.json is not the file of the lock commit")
    for name in FILES:                                                         # SHA-256 against the approval, and Git's own number against the commit
        raw = (HERE / name).read_bytes()
        if there.get(name) != hashlib.sha1(b"blob %d\0" % len(raw) + raw).hexdigest(): raise ValueError(f"{name} is not the file of the lock commit")
    return commit, int(time)


def draft(day): return json.dumps({"approved_by": "Chad Holland", "date": day, "files": {n: digest(n) for n in FILES}}, indent=1) + "\n"


if __name__ == "__main__":
    if sys.argv[1:2] == ["--draft"] and len(sys.argv) == 3: print(draft(sys.argv[2]), end=""); sys.exit()
    try: print("APPROVED", approval(), "LOCK", *lock())
    except ValueError as why: sys.exit(f"HOLD: {why}")
