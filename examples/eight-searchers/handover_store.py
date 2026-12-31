"""One JSON file per map, so that a stopped run can go on and a finished one can be checked."""
import json
import os
import platform
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parent
CODE = ("search.py", "handover.py", "handover_phase.py", "handover_runner.py", "handover_score.py", "handover_store.py")


def code_hash():
    return sha256("".join(sha256((HERE / f).read_bytes()).hexdigest() for f in CODE).encode()).hexdigest()


def stamp(seed, study):
    return dict(seed=seed, study=study, code=code_hash(), python=platform.python_version())


def path(folder, seed):
    return Path(folder) / f"map-{seed:05d}.json"


def exists(folder, seed):
    return path(folder, seed).exists()


def save(folder, seed, study, arms):
    Path(folder).mkdir(parents=True, exist_ok=True)
    body = dict(stamp(seed, study), arms={f"{a} {b}": row for (a, b), row in arms.items()})
    text = json.dumps(body, sort_keys=True, separators=(",", ":"))
    part = path(folder, seed).with_suffix(".part")  # a stop while writing must not leave half a map
    part.write_text(json.dumps(dict(sha256=sha256(text.encode()).hexdigest(), body=body), sort_keys=True))
    os.replace(part, path(folder, seed))


def tuples(x):
    return tuple(map(tuples, x)) if isinstance(x, list) else {k: tuples(v) for k, v in x.items()} if isinstance(x, dict) else x


def load(folder, seeds, study):
    """Rows for the scorer. Refuses a changed file, other code, another Python, another study and maps nobody asked for."""
    found = {p.name for p in Path(folder).glob("map-*.json")}
    if found != {path(folder, s).name for s in seeds}:
        raise ValueError("missing or unexpected map files")
    rows = []
    for s in seeds:
        whole = json.loads(path(folder, s).read_text())
        body = whole["body"]
        text = json.dumps(body, sort_keys=True, separators=(",", ":"))
        if sha256(text.encode()).hexdigest() != whole["sha256"]:
            raise ValueError(f"map {s}: the file was changed")
        for key, value in stamp(s, study).items():
            if body[key] != value:
                raise ValueError(f"map {s}: {key} is {body[key]!r}, expected {value!r}")
        rows.append((s, {(k.split()[0], int(k.split()[1])): tuples(row) for k, row in body["arms"].items()}))
    return rows
