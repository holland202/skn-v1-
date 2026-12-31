"""My own faults against the nine tests at f90870f. First 15: the exact replacements of duet/001. Scratch copies only."""
import os, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
EX = sys.argv[1]; src = open(EX + '/handover.py').read()
SORT = 'elif arm in ("NEAR", "MISPLACED", "ROTATED"):'
M = [
 ('M1 pool includes both replaced walkers', "for mask in masks[2:]:", "for mask in masks:"),
 ('M2 pool includes walker 1', "for mask in masks[2:]:", "for mask in masks[1:]:"),
 ('M3 no wraparound in x', "min(dx, 40 - dx)", "dx"),
 ('M4* no wraparound in y', "min(dy, 40 - dy)", "dy"),
 ('M5* tie order reversed', "(distance(position, f % SIZE), f)", "(distance(position, f % SIZE), -f)"),
 ('M6 classes swapped in unpack', "kind == 1 + walker % 2", "kind == 2 - walker % 2"),
 ('M7* zero shift possible', "rng.randrange(1, SIZE)", "rng.randrange(0, SIZE)"),
 ('M8* shift only sideways', "+ 40 * ((cell // 40 + dy) % 40)", "+ 40 * (cell // 40)"),
 ('M9* MISPLACED takes the first facts', SORT, 'elif arm == "MISPLACED":\n        pass\n    elif arm in ("NEAR", "ROTATED"):'),
 ('M10* RANDOM is not random', "rng.shuffle(facts)", "pass"),
 ('M11* random arms ignore the seed', "rng = Random(seed)", "rng = Random(0)"),
 ('M12 budget off by one', "facts[:budget]", "facts[:budget + 1]"),
 ('M13* distance ignores the position', "distance(position, f % SIZE)", "distance(0, f % SIZE)"),
 ('M14* shift wraps wrongly', "(cell // 40 + dy) % 40", "min(cell // 40 + dy, 39)"),
 ('M15 VETERAN gets a neighbour too', "return masks[walker]", "return masks[walker] | masks[7 if walker == 0 else 2]"),
 ('R1 zero rotation possible', "rng.randrange(1, 4)", "rng.randrange(0, 4)"),
 ('R2 rotation ignores the seed', "turns = rng.randrange(1, 4)", "turns = Random(0).randrange(1, 4)"),
 ('R3 never 270 degrees', "rng.randrange(1, 4)", "rng.randrange(1, 3)"),
 ('R4 counterclockwise', "x, y = -y, x", "x, y = y, -x"),
 ('R5 rotation round cell 0', "x0, y0 = position % 40, position // 40", "x0, y0 = 0, 0"),
 ('R6 ROTATED takes the first facts', SORT, 'elif arm == "ROTATED":\n        pass\n    elif arm in ("NEAR", "MISPLACED"):'),
 ('R7 mirror instead of turn', "x, y = -y, x", "x, y = y, x"),
 ('R8 always 90 degrees', "rng.randrange(1, 4) if", "(rng.randrange(1, 4) and 1) if"),
 ('R9 block marks not rotated', "        if turns:", "        if turns and kind == 0:"),
 ('B1 default budget 99', "budget=100", "budget=99"),
 ('B2 RANDOM limited to the 100 nearest', "        rng.shuffle(facts)", "        facts = sorted(facts, key=lambda f: distance(position, f % SIZE))[:100]\n        rng.shuffle(facts)"),
]
def one(m):
    name, a, b = m; assert not a or src.count(a) == 1, name
    with tempfile.TemporaryDirectory(dir=os.environ['HOME']) as d:
        open(d + '/handover.py', 'w').write(src.replace(a, b) if a else src); shutil.copy(EX + '/test_handover.py', d)
        r = subprocess.run([sys.executable, '-m', 'unittest', 'test_handover'], cwd=d, capture_output=True, text=True)
    return f"{'caught' if r.returncode else 'PASSES':7} {name}"
with ThreadPoolExecutor(4) as p:
    for l in p.map(one, [('unchanged', '', '')] + M): print(l)
