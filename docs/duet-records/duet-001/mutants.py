"""Which planted faults do the six tests catch, and does my check catch the rest? Scratch copies only."""
import os, shutil, subprocess, sys, tempfile
EX = sys.argv[1]; src = open(EX + '/handover.py').read()
M = {
 'M1 pool includes both replaced walkers': ("for mask in masks[2:]:", "for mask in masks:"),
 'M2 pool includes walker 1': ("for mask in masks[2:]:", "for mask in masks[1:]:"),
 'M3 no wraparound in x': ("min(dx, 40 - dx)", "dx"),
 'M4 no wraparound in y': ("min(dy, 40 - dy)", "dy"),
 'M5 tie order reversed': ("(distance(position, f % SIZE), f)", "(distance(position, f % SIZE), -f)"),
 'M6 classes swapped in unpack': ("kind == 1 + walker % 2", "kind == 2 - walker % 2"),
 'M7 zero shift possible': ("rng.randrange(1, SIZE)", "rng.randrange(0, SIZE)"),
 'M8 shift only sideways': ("+ 40 * ((cell // 40 + dy) % 40)", "+ 40 * (cell // 40)"),
 'M9 MISPLACED takes the first facts, not the nearest': ('elif arm in ("NEAR", "MISPLACED"):', 'elif arm == "MISPLACED":\n        pass\n    elif arm == "NEAR":'),
 'M10 RANDOM is not random': ("rng.shuffle(facts)", "pass"),
 'M11 RANDOM ignores its seed': ("rng = Random(seed)", "rng = Random(0)"),
 'M12 budget off by one': ("facts[:budget]", "facts[:budget + 1]"),
 'M13 distance ignores the position': ("distance(position, f % SIZE)", "distance(0, f % SIZE)"),
 'M14 shift wraps wrongly': ("(cell // 40 + dy) % 40", "min(cell // 40 + dy, 39)"),
 'M15 VETERAN gets the pool': ("return masks[walker]", "return masks[walker] | masks[7 if walker == 0 else 2]"),
}
for name, (a, b) in {'M0 unchanged': ('', ''), **M}.items():
    assert not a or src.count(a) == 1, name
    with tempfile.TemporaryDirectory(dir=os.environ['HOME']) as d:
        open(d + '/handover.py', 'w').write(src.replace(a, b) if a else src)
        for f in ('test_handover.py', 'search.py'): shutil.copy(EX + '/' + f, d)
        t = subprocess.run([sys.executable, '-m', 'unittest', 'test_handover'], cwd=d, capture_output=True, text=True).returncode
        c = subprocess.run([sys.executable, 'check.py', d], capture_output=True, text=True)
        lines = [l for l in c.stdout.splitlines() if l[:2] in ('1 ', '2 ', '3 ')]
        mine = c.returncode != 0 or any(('mismatches' in l and 'mismatches 0 of' not in l) or ('wrong' in l and not l.endswith('wrong 0')) for l in lines)
    print(f"{name:55} six tests: {'caught' if t else 'PASS':7} my check: {'caught' if mine else 'PASS'}")
