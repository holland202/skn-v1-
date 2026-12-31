"""My own faults in handover_phase.py: do the phase tests see them, and does the comparison with search.py?"""
import subprocess, sys, tempfile, os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
EX = Path(sys.argv[1]); HERE = Path(__file__).resolve().parent
S = (EX / 'handover_phase.py').read_text()
M = [
 ("M1 every walker uses walker 0's draw", "for i, u in enumerate(draws):", "for i, u in enumerate(draws[:1] * 8):"),
 ("M2 draw ignored, always the first tie", "ties[int(draw * len(ties))]", "ties[0]"),
 ("M3 no preference for a reported gap", "2 if z in gap", "1 if z in gap"),
 ("M4 routing crosses blocked cells", "if w not in seen and w not in blocked:", "if w not in seen:"),
 ("M5 routing ignores the tie draw", "queue = queue[index:] + queue[:index]", "pass"),
 ("M6 routing looks no further than the neighbours", "        for v, step in queue:\n", "        for v, step in queue[:]:\n"),
 ("M7 no routing at all", "if best == 0:", "if False:"),
 ("M8 known wins over blocked", "-1 if z in blocked else 0 if z in know", "0 if z in know else -1 if z in blocked"),
 ("M9 north and west swapped", "((0, 1), (1, 0), (0, -1), (-1, 0))", "((0, 1), (1, 0), (-1, 0), (0, -1))"),
 ("M10 blocked cell stored for the other class", "(SIZE * (1 + i % 2) if bad", "(SIZE * (2 - i % 2) if bad"),
 ("M11 class 1 can enter every cell", "bad = requirements[z] not in (-1, i % 2)", "bad = requirements[z] not in (-1, i % 2) and i % 2 == 0"),
 ("M12 walkers move in reverse order", "for i, u in enumerate(draws):", "for i, u in reversed(list(enumerate(draws))):"),
 ("M13 blocked attempt counts as a visit", "            visited.add(z)\n        masks", "        visited.add(z)\n        masks"),
 ("M14 newcomers keep their own old facts", "packets + state.masks[2:]", "tuple(p | m for p, m in zip(packets, state.masks)) + state.masks[2:]"),
 ("M15 both newcomers get walker 0's seed", "seed=seeds[i]", "seed=seeds[0]"),
 ("M16 both newcomers get walker 0's position", "state.positions[i], arm", "state.positions[0], arm"),
 ("M17 budget not passed on", "arm, budget,\n", "arm, 100,\n"),
 ("M18 packet seed ignores the study label", 'f"{study!r}|{world_seed}|{walker}"', 'f"{world_seed}|{walker}"'),
 ("M19 newcomers hear one survivor", "    return State(tuple(pos), tuple(masks), frozenset(visited))", "    masks[0] |= state.masks[7]\n    return State(tuple(pos), tuple(masks), frozenset(visited))"),
]
def one(m):
    name, a, b = m; assert S.count(a) == 1, (name, S.count(a)); src = S.replace(a, b); compile(src, name, 'exec')
    with tempfile.TemporaryDirectory() as d:
        d = Path(d); (d / 'handover_phase.py').write_text(src)
        for f in ('handover.py', 'test_handover_phase.py'): (d / f).write_text((EX / f).read_text())
        t = subprocess.run([sys.executable, '-m', 'unittest', 'test_handover_phase'], cwd=d, capture_output=True, text=True)
        o = subprocess.run([sys.executable, HERE / 'diff.py', EX, d], capture_output=True, text=True, env={**os.environ, 'PICK': 'formula/0 maze/1'})
    err = 'Traceback' in o.stderr and 'AssertionError' not in o.stderr
    return f"{'caught ' if t.returncode else 'PASSES '} | {'caught ' if o.returncode else 'PASSES '}{'(crash) ' if err else ''}| {name}", bool(t.returncode), bool(o.returncode)
with ThreadPoolExecutor(4) as p: out = list(p.map(one, M))
print('phase tests | vs search.py | fault'); print(*(x[0] for x in out), sep='\n')
print('escaped the phase tests:', sum(not x[1] for x in out), 'of', len(M), '; escaped the comparison:', sum(not x[2] for x in out))
