import subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
EX = Path(sys.argv[1]); R, S = ((EX / f).read_text() for f in ('handover_runner.py', 'handover_score.py'))
M = [
 ('R1 ring passes facts one way only', R, 'old[i] | old[(i-1)%8] | old[(i+1)%8]', 'old[i] | old[(i-1)%8]'),
 ('R2 no sharing in step 80', R, 'attempts, fresh = ring_tick(state,', 'attempts, fresh = (ring_tick if t < 79 else silent_tick)(state,'),
 ('R3 movement draws restart after handover', R, 'silent_tick(prev, world.requirements, world.draws[8*t:8*t+8])', 'silent_tick(prev, world.requirements, world.draws[8*(t-80):8*(t-80)+8])'),
 ('R4 team cells count newcomers only', R, 'cells=len(after)', 'cells=sum(counts)'),
 ('R5 team cells count the first 80 steps too', R, 'cells=len(after)', 'cells=len(state.visited)'),
 ('R6 nine-fact gate switched off', R, '.bit_count()<=9', '.bit_count()<=4800'),
 ('R7 survivor gate switched off', R, 'require(survivor==survivor_reference,', 'require(True,'),
 ('R8 newcomer credit includes walker 2', R, 'sum(i<2 for i,z in fresh)', 'sum(i<3 for i,z in fresh)'),
 ('R9 both newcomers get one packet seed', R, 'packet_seed(study,s,i)', 'packet_seed(study,s,0)'),
 ('R10 packet seed ignores the map', R, 'packet_seed(study,s,i)', 'packet_seed(study,0,i)'),
 ('R11 make_world: one class only', R, '[0]*400 + [1]*400', '[0]*800'),
 ('R12 make_world: clusters 1.5 times as wide', R, 'round(r.gauss(0, 2))) % 40\n            y', 'round(r.gauss(0, 3))) % 40\n            y'),
 ('R13 make_world: another movement stream', R, 'Random(70000 + seed)', 'Random(70001 + seed)'),
 ('R14 used-seed list holds one seed per block', R, 'range(start, start+256)', 'range(start, start+1)'),
 ('R15 map 10000 counted as uniform', R, 'sum(s < 10000 for s in seeds)', 'sum(s <= 10000 for s in seeds)'),
 ('R16 overlap with true facts misreported', R, '(p & full & (kindmask', '(p & near & (kindmask'),
 ('R17 distances measured from newcomer 0', R, 'distance(snapshot.positions[i],bit', 'distance(snapshot.positions[0],bit'),
 ('S1 P2 asks for 0.6', S, '10*(a-n)-7*(f-n), 10*(a-r), 10*(a-t), 10*(a-n), 10*(t-n))\n\n\ndef target', '10*(a-n)-6*(f-n), 10*(a-r), 10*(a-t), 10*(a-n), 10*(t-n))\n\n\ndef target'),
 ('S2 P3 and P4 swapped', S, 'NAMES=("P1","P2","P3","P4"', 'NAMES=("P1","P2","P4","P3"'),
 ('S3 budget 50 scored for NEAR', S, 'n,f,a,r,t = y("NONE"),y("FULL"),y("NEAR",100),y("RANDOM",100),y("ROTATED",100)\n    return (10*(f-n), 10*(a-n)-7*(f-n), 10*(a-r), 10*(a-t), 10*(a-n), 10*(t-n))\n\n\ndef target', 'n,f,a,r,t = y("NONE"),y("FULL"),y("NEAR",50),y("RANDOM",100),y("ROTATED",100)\n    return (10*(f-n), 10*(a-n)-7*(f-n), 10*(a-r), 10*(a-t), 10*(a-n), 10*(t-n))\n\n\ndef target'),
 ('S4 MISPLACED scored for ROTATED', S, 'y("ROTATED",100)\n    return (10*(f-n), 10*(a-n)-7*(f-n), 10*(a-r), 10*(a-t), 10*(a-n), 10*(t-n))\n\n\ndef target', 'y("MISPLACED",100)\n    return (10*(f-n), 10*(a-n)-7*(f-n), 10*(a-r), 10*(a-t), 10*(a-n), 10*(t-n))\n\n\ndef target'),
 ('S5 layouts not kept apart in the bootstrap', S, '[group[rng.randrange(len(group))] for group in groups for _ in group]', '[(groups[0]+groups[1])[rng.randrange(2*len(group))] for group in groups for _ in group]'),
 ('S6 no correction for six comparisons', S, 'p=.05/(2*len(NAMES))', 'p=.05/2'),
 ('S7 P2 judged although P1 failed', S, 'if metrics["P1"][-1]!="SUPPORTED":', 'if False:'),
 ('S8 P3 threshold 0.4', S, '"P3":(.5,">=")', '"P3":(.4,">=")'),
 ('S9 P4 supported at exactly 0', S, '"P4":(0,">")', '"P4":(0,">=")'),
 ('S10 rotated effect with the wrong sign', S, '"POSITIVE" if lo>0 else "NEGATIVE" if hi<0', '"NEGATIVE" if lo>0 else "POSITIVE" if hi<0'),
 ('S11 bootstrap seed ignored', S, 'Random(bootstrap_seed)', 'Random(0)'),
 ('S12 REFUTED also when the interval touches the threshold', S, '"REFUTED" if hi<threshold', '"REFUTED" if hi<=threshold'),
 ('S13 arm set not checked', S, 'require(set(row)==set(ARMS), "wrong arm set")', 'pass'),
 ('S14 unresolved reported as refuted', S, 'if lo>=threshold else "REFUTED" if hi<threshold else "UNRESOLVED"', 'if lo>=threshold else "REFUTED"'),
 ('S15 repaired share from the wrong arm', S, 'near = arms[("NEAR",100)]', 'near = arms[("NEAR",25)]'),
 ('S16 shortfall at step 40 taken at 60', S, 'for t in (10,20,40,80)', 'for t in (10,20,60,80)'),
]
def one(m):
    name, src, a, b = m; assert src.count(a) == 1, (name, src.count(a)); new = src.replace(a, b); compile(new, name, 'exec')
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        for f in ('handover.py', 'handover_phase.py', 'handover_runner.py', 'handover_score.py', 'search.py', 'test_handover_runner.py'): (d / f).write_text((EX / f).read_text())
        (d / 'test_duet_005.py').write_text(open('test_duet_005.py').read())
        (d / ('handover_runner.py' if src is R else 'handover_score.py')).write_text(new)
        r = subprocess.run([sys.executable, '-m', 'unittest', 'test_duet_005'], cwd=d, capture_output=True, text=True)
    return f"{'caught ' if r.returncode else 'PASSES '} {name}"
k, n = int(sys.argv[2]), int(sys.argv[3])
with ThreadPoolExecutor(4) as p:
    for x in p.map(one, [m for m in M if m[0].split()[0] in ('R6','R16','R15','R7','S5')]): print(x, flush=True)
