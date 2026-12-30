"""Plant faults in handover_runner.py, handover_score.py and handover_store.py: test_handover_strict.py must see every one."""
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
FILES = ("search.py", "handover.py", "handover_phase.py", "handover_runner.py", "handover_score.py", "handover_store.py",
         "test_handover_runner.py", "test_handover_strict.py")
R, S, T = ((HERE / f).read_text() for f in ("handover_runner.py", "handover_score.py", "handover_store.py"))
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
 ('R15 uniform and clustered not counted', R, 'require(sum(s < 10000 for s in seeds) == per_stratum, "unbalanced strata")', 'pass'),
 ('R18 used seeds may be text', R, 'all(type(s) is int for s in used)', 'True'),
 ('R19 a used list may be short', R, 'KNOWN_USED <= set(used)', 'True'),
 ('R20 terrain may be True or 1.0', R, 'type(x) is int and x in', 'x in'),
 ('R21 a target may be 21.0', R, 'type(z) is int and 0<=z<1600 for z in world.targets', '0<=z<1600 for z in world.targets'),
 ('R22 a finished map runs again', R, 'if not store.exists(folder, s):', 'if True:'),
 ('R16 overlap with true facts misreported', R, '(p & full & (kindmask', '(p & near & (kindmask'),
 ('R17 distances measured from newcomer 0', R, 'distance(snapshot.positions[i],bit', 'distance(snapshot.positions[0],bit'),
 ('S1 P2 asks for 0.6', S, '10*(a-n)-7*(f-n), 10*(a-r), 10*(a-t), 10*(a-n), 10*(t-n))\n\n\ndef target', '10*(a-n)-6*(f-n), 10*(a-r), 10*(a-t), 10*(a-n), 10*(t-n))\n\n\ndef target'),
 ('S2 P3 and P4 swapped', S, 'NAMES=("P1","P2","P3","P4"', 'NAMES=("P1","P2","P4","P3"'),
 ('S3 budget 50 scored for NEAR', S, 'n,f,a,r,t = y("NONE"),y("FULL"),y("NEAR",100),y("RANDOM",100),y("ROTATED",100)\n    return (10*(f-n), 10*(a-n)-7*(f-n), 10*(a-r), 10*(a-t), 10*(a-n), 10*(t-n))\n\n\ndef target', 'n,f,a,r,t = y("NONE"),y("FULL"),y("NEAR",50),y("RANDOM",100),y("ROTATED",100)\n    return (10*(f-n), 10*(a-n)-7*(f-n), 10*(a-r), 10*(a-t), 10*(a-n), 10*(t-n))\n\n\ndef target'),
 ('S4 MISPLACED scored for ROTATED', S, 'y("ROTATED",100)\n    return (10*(f-n), 10*(a-n)-7*(f-n), 10*(a-r), 10*(a-t), 10*(a-n), 10*(t-n))\n\n\ndef target', 'y("MISPLACED",100)\n    return (10*(f-n), 10*(a-n)-7*(f-n), 10*(a-r), 10*(a-t), 10*(a-n), 10*(t-n))\n\n\ndef target'),
 ('S5 layouts not kept apart in the bootstrap', S, 'draws=[[] for _ in NAMES]\n    for _ in range(replicates):\n        sampled=[group[rng.randrange(len(group))] for group in groups for _ in group]', 'draws=[[] for _ in NAMES]\n    for _ in range(replicates):\n        sampled=[(groups[0]+groups[1])[rng.randrange(2*len(group))] for group in groups for _ in group]'),
 ('S25 layouts not kept apart in the gate', S, 'draws=[[] for _ in SCORED]\n    for _ in range(replicates):\n        sampled=[group[rng.randrange(len(group))] for group in groups for _ in group]', 'draws=[[] for _ in SCORED]\n    for _ in range(replicates):\n        sampled=[(groups[0]+groups[1])[rng.randrange(2*len(group))] for group in groups for _ in group]'),
 ('S6 no correction for six comparisons', S, 'p=.05/(2*len(NAMES))', 'p=.05/2'),
 ('S7 P2 judged although P1 failed', S, 'if metrics["P1"][-1]!="SUPPORTED":', 'if False:'),
 ('S8 P3 threshold 0.4', S, '"P3":(.5,">=")', '"P3":(.4,">=")'),
 ('S9 P4 supported at exactly 0', S, '"P4":(0,">")', '"P4":(0,">=")'),
 ('S10 rotated effect with the wrong sign', S, '"POSITIVE" if lo>0 else "NEGATIVE" if hi<0', '"NEGATIVE" if lo>0 else "POSITIVE" if hi<0'),
 ('S11 bootstrap seed ignored', S, 'rng=Random(bootstrap_seed)\n    draws=[[] for _ in NAMES]', 'rng=Random(0)\n    draws=[[] for _ in NAMES]'),
 ('S26 bootstrap seed ignored in the gate', S, 'rng=Random(bootstrap_seed)\n    draws=[[] for _ in SCORED]', 'rng=Random(0)\n    draws=[[] for _ in SCORED]'),
 ('S12 REFUTED also when the interval touches the threshold', S, '"REFUTED" if hi<threshold', '"REFUTED" if hi<=threshold'),
 ('S13 arm set not checked', S, 'require(set(row)==set(ARMS), "wrong arm set")', 'pass'),
 ('S14 unresolved reported as refuted', S, 'if lo>=threshold else "REFUTED" if hi<threshold else "UNRESOLVED"', 'if lo>=threshold else "REFUTED"'),
 ('S15 repaired share from the wrong arm', S, 'near = arms[("NEAR",100)]', 'near = arms[("NEAR",25)]'),
 ('S16 shortfall at step 40 taken at 60', S, 'for t in (10,20,40,80)', 'for t in (10,20,60,80)'),
 ('S17 row order matters', S, 'rows=sorted(rows, key=lambda pair: pair[0])  # the limits', 'pass  # the limits'),
 ('S18 arms may differ before the handover', S, 'len({v["pre_targets"] for v in row.values()})==1', 'True'),
 ('S19 more new cells than moves', S, 'v["cells"]<=v["accepted"]', 'True'),
 ('S20 packets above the budget', S, '0<=n<=limit', '0<=n<=4800'),
 ('S21 gate never fires', S, 'lo<=0<=hi)', 'True)'),
 ('S22 gate ignored', S, 'if not all(v[-1] for v in gate.values()):', 'if False:'),
 ('S23 gate compares with cells/10', S, '20*row[a]["targets"]-row[a]["cells"]', '20*row[a]["targets"]-2*row[a]["cells"]'),
 ('S24 gate leaves out an arm', S, '("RANDOM",100),("ROTATED",100))\n\n\ndef calibration', '("RANDOM",100))\n\n\ndef calibration'),
 ('T1 a changed file is accepted', T, 'hexdigest() != whole["sha256"]', 'hexdigest() is None'),
 ('T2 stamps are not compared', T, 'if body[key] != value:', 'if False:'),
 ('T3 unknown maps are accepted', T, 'if found != {', 'if not found >= {'),
 ('T4 budget lost in the file', T, 'f"{a} {b}"', 'f"{a} 0"'),
 ('T5 lists stay lists', T, 'return tuple(map(tuples, x)) if isinstance(x, list)', 'return list(map(tuples, x)) if isinstance(x, list)'),
]


def run(name="none", source=None, new=None):
    with tempfile.TemporaryDirectory() as d:
        for f in FILES:
            text = (HERE / f).read_text()
            (Path(d) / f).write_text(new if source is not None and text == source else text)
        r = subprocess.run([sys.executable, "-m", "unittest", "test_handover_strict"], cwd=d, capture_output=True, text=True, timeout=300)
    return name, r.returncode != 0 and ("FAIL:" in r.stderr or "ERROR: test_" in r.stderr)


def main():
    if run()[1]:
        print("the unbroken code fails, so nothing below would mean anything")
        return 1
    jobs = []
    for name, source, old, new in M:
        assert source.count(old) == 1, (name, source.count(old))
        jobs.append((name, source, source.replace(old, new)))
        compile(jobs[-1][2], name, "exec")
    with ThreadPoolExecutor(4) as pool:
        out = list(pool.map(lambda j: run(*j), jobs))
    for name, seen in out:
        print("caught " if seen else "ESCAPED", name)
    print(f"{sum(seen for _, seen in out)}/{len(out)} caught")
    return int(not all(seen for _, seen in out))


if __name__ == "__main__":
    sys.exit(main())
