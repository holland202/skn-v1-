"""Exercise semantic mutations on synthetic tests only."""
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
SOURCE = (ROOT / "handover.py").read_text()
TESTS = (ROOT / "test_handover.py").read_text()
MUTATIONS = [
    ("no y wrap", "min(dy, 40 - dy)", "dy"),
    ("reverse tie order", "distance(position, f % SIZE), f", "distance(position, f % SIZE), -f"),
    ("zero shift allowed", "rng.randrange(1, SIZE)", "rng.randrange(0, SIZE)"),
    ("sideways only", "((cell // 40 + dy) % 40)", "((cell // 40) % 40)"),
    ("bad shift wrap", "(cell % 40 + dx) % 40", "(cell % 40 + dx) % 39"),
    ("misplaced skips NEAR", "facts.sort(key=lambda f: (distance(position, f % SIZE), f))",
     "if arm != \"MISPLACED\":\n            facts.sort(key=lambda f: (distance(position, f % SIZE), f))"),
    ("random no shuffle", "rng.shuffle(facts)", "pass"),
    ("random ignores seed", "rng.shuffle(facts)", "Random(0).shuffle(facts)"),
    ("distance ignores newcomer", "distance(position, f % SIZE)", "distance(0, f % SIZE)"),
    ("zero rotation allowed", "rng.randrange(1, 4)", "rng.randrange(0, 4)"),
    ("rotation ignores seed", "rng.randrange(1, 4)", "Random(0).randrange(1, 4)"),
    ("default budget 99", "budget=100", "budget=99"),
    ("accepts invalid seed", "if type(seed) is not int or seed < 0:", "if False:"),
    ("accepts bool budget", "type(budget) is not int", "not isinstance(budget, int)"),
    ("accepts bool donor mask", "any(type(m) is not int", "any(not isinstance(m, int)"),
    ("accepts bool unpack mask", "type(mask) is not int", "not isinstance(mask, int)"),
    ("accepts oversized budget", "not 0 <= budget <= 3 * SIZE", "budget < 0"),
]


def run(source):
    with tempfile.TemporaryDirectory() as folder:
        p = Path(folder)
        (p / "handover.py").write_text(source)
        (p / "test_handover.py").write_text(TESTS)
        return subprocess.run([sys.executable, "-m", "unittest", "-v", "test_handover"],
                              cwd=p, capture_output=True, text=True, timeout=30)


def main():
    base = run(SOURCE)
    if base.returncode != 0:
        print(base.stdout + base.stderr)
        return 1
    print("baseline PASS")
    escaped = 0
    for name, old, new in MUTATIONS:
        assert old != new and SOURCE.count(old) == 1, name
        mutant = SOURCE.replace(old, new, 1)
        compile(mutant, "handover.py", "exec")
        result = run(mutant)
        failed = result.returncode != 0 and ("FAIL:" in result.stderr or "ERROR: test_" in result.stderr)
        print(f"{'caught' if failed else 'ESCAPED'}: {name}")
        escaped += not failed
    print(f"{len(MUTATIONS) - escaped}/{len(MUTATIONS)} caught")
    return int(bool(escaped))


if __name__ == "__main__":
    sys.exit(main())
