"""May the final run start, and from which lock? (PLAN section 8)   python3 gate.py  |  python3 gate.py --draft DATE  |  python3 gate.py --record

Approval is a file, APPROVAL.json, and no sentence in a text: Chad Holland's name, a date, and the SHA-256 of every file in FILES, no more and no fewer. The lock is the one commit on main of
skn-v1- that brought this file in. The history of a repository can be written by hand, so its time counts only if GitHub's own public record of the pull request says the same. --record fetches that record
into MERGE-RECORD.json. What stays: these files show which bytes were approved and when they were merged. They cannot show who pressed the button."""
import datetime
import hashlib
import json
import re
import subprocess
import sys
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPOSITORY, BRANCH = r"(https://github\.com/|git@github\.com:)holland202/skn-v1-(\.git)?/?", "origin/main"
FILES = ("PLAN-REV2.md", "tapes2.py", "engine2.py", "check2.py", "contrasts.py", "interval2.py", "beacon.py", "gate.py", "final.py", "replicate.py", "release.py", "report.py", "plan_scorer.py",
         "independent/reference.py", "independent/endpoints.py", "independent/scorer.py", "forecasts/COMMITMENTS.json")
PLANNED = datetime.date(2026, 12, 31)
SOURCE = "https://api.github.com/search/issues?q=repo:holland202/skn-v1-+is:pr+is:merged&sort=updated&order=desc&per_page=50"
SECONDS = 5                                     # GitHub writes the commit and the record within a second or so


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


def pull_request(commit):
    """The number of the pull request that GitHub names in the merge."""
    title = git("log", "-1", "--format=%s", commit).decode().strip(); m = re.match(r"Merge pull request #(\d+) from holland202/", title) or re.search(r"\(#(\d+)\)$", title)
    if not m: raise ValueError("the lock commit is not the merge of a pull request")
    return int(m[1])


def recorded(number, time):
    """GitHub's record has to name the same pull request and, but for a few seconds, the same time."""
    path = HERE / "MERGE-RECORD.json"
    if not path.is_file(): raise ValueError("there is no MERGE-RECORD.json, python3 gate.py --record fetches it")
    try: doc = json.loads(path.read_text(encoding="utf8"), object_pairs_hook=unique); merged = datetime.datetime.strptime(doc["merged_at"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.timezone.utc)
    except (KeyError, TypeError, ValueError): raise ValueError("MERGE-RECORD.json cannot be read") from None
    if doc.get("url") != f"https://github.com/holland202/skn-v1-/pull/{number}" or doc.get("source") != SOURCE: raise ValueError("MERGE-RECORD.json belongs to another pull request")
    if abs(merged.timestamp() - time) > SECONDS: raise ValueError("GitHub's record gives another time than the commit")


def fetch():
    number = pull_request(lock(check=False)[0])
    with urllib.request.urlopen(urllib.request.Request(SOURCE, headers={"Accept": "application/vnd.github+json"}), timeout=60) as answer: items = json.load(answer)["items"]
    found = [i for i in items if i["number"] == number]
    if len(found) != 1: raise ValueError(f"GitHub's list does not show pull request {number}")
    text = json.dumps({"source": SOURCE, "read_at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "url": found[0]["html_url"], "merged_at": found[0]["pull_request"]["merged_at"]}, indent=1) + "\n"
    with open(HERE / "MERGE-RECORD.json", "x", encoding="utf8") as f: f.write(text)
    return text


def lock(check=True):
    """(commit, time in UTC seconds) of the one commit on main that brought the approval in. The approved files there are the ones in this folder, and GitHub's record confirms the time."""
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
    day = datetime.datetime.fromtimestamp(int(time), datetime.timezone.utc)
    if day.date() < max(PLANNED, datetime.date.fromisoformat(json.loads((HERE / "APPROVAL.json").read_text())["date"])) or day > datetime.datetime.now(datetime.timezone.utc): raise ValueError("the lock is older than the plan or the approval, or lies in the future")
    if check: recorded(pull_request(commit), int(time))
    return commit, int(time)


def draft(day): return json.dumps({"approved_by": "Chad Holland", "date": day, "files": {n: digest(n) for n in FILES}}, indent=1) + "\n"


if __name__ == "__main__":
    if sys.argv[1:2] == ["--draft"] and len(sys.argv) == 3: print(draft(sys.argv[2]), end=""); sys.exit()
    try:
        approval()
        if sys.argv[1:] == ["--record"]: print(fetch(), end="")
        print("APPROVED", approval(), "LOCK", *lock())
    except (ValueError, OSError) as why: sys.exit(f"HOLD: {why}")
