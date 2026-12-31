"""Draft scorer for matched coverage contrasts; no default seed or study results."""
from math import ceil
from random import Random
from handover_runner import ARMS, require, validate_manifest

NAMES=("P1","P2","P3","P4","direct","rotate_effect")


def contrasts(row):
    """Integer numerators in units of 1/200 expected target."""
    def y(arm,b=0): return row[(arm,b)]["cells"]
    n,f,a,r,t = y("NONE"),y("FULL"),y("NEAR",100),y("RANDOM",100),y("ROTATED",100)
    return (10*(f-n), 10*(a-n)-7*(f-n), 10*(a-r), 10*(a-t), 10*(a-n), 10*(t-n))


def target_contrasts(row):
    """Descriptive actual post-handoff target contrasts, in tenths of a target.

    Kept separate from the prospective coverage-primary inference.
    """
    def y(arm,b=0): return row[(arm,b)]["targets"]
    n,f,a,r,t = y("NONE"),y("FULL"),y("NEAR",100),y("RANDOM",100),y("ROTATED",100)
    return (10*(f-n), 10*(a-n)-7*(f-n), 10*(a-r), 10*(a-t), 10*(a-n), 10*(t-n))


def validate_rows(rows, seeds, used, per_stratum=256):
    validate_manifest(seeds,used,per_stratum)
    require(len(rows)==len(seeds), "missing or repeated row")
    ids=[s for s,_ in rows]
    require(len(set(ids))==len(ids) and set(ids)==set(seeds), "wrong or repeated map")
    for _, row in rows:
        require(set(row)==set(ARMS), "wrong arm set")
        for v in row.values():
            require(type(v["cells"]) is int and 0<=v["cells"]<=640 and
                    type(v["targets"]) is int and 0<=v["targets"]<=min(80,v["cells"]),
                    "invalid coverage")
            require(all(type(v[k]) is int and 0<=v[k]<=1280 for k in ("accepted","blocked")) and
                    all(type(v[k]) is int and 0<=v[k]<=80 for k in ("pre_targets","final_targets")) and
                    v["accepted"]+v["blocked"]==1280 and
                    v["pre_targets"]+v["targets"]==v["final_targets"], "invalid totals")
            require(len(v["newcomer"])==80 and all(type(n) is int and 0<=n<=2 for n in v["newcomer"]),
                    "invalid newcomer counts")
            require(sum(v["newcomer"])<=v["cells"], "newcomer count exceeds team coverage")
            require(v["cells"]<=v["accepted"], "more new cells than accepted moves")
        require(len({v["pre_targets"] for v in row.values()})==1, "arms of one map differ before the handover")
        for (arm,budget),v in row.items():
            limit = 0 if arm=="NONE" else 4800 if arm in ("FULL","VETERAN") else budget
            require(len(v["packets"])==2 and all(type(n) is int and 0<=n<=limit for n in v["packets"]),
                    "packet larger than its budget")


def verdict(lo,hi,threshold,direction):
    if direction==">=":
        return "SUPPORTED" if lo>=threshold else "REFUTED" if hi<threshold else "UNRESOLVED"
    return "SUPPORTED" if lo>threshold else "REFUTED" if hi<=threshold else "UNRESOLVED"


def score(rows,seeds,used,*,bootstrap_seed,replicates=100000,per_stratum=256):
    validate_rows(rows,seeds,used,per_stratum)
    require(type(bootstrap_seed) is int and bootstrap_seed>=0 and type(replicates) is int and replicates>=240, "bad bootstrap")
    rows=sorted(rows, key=lambda pair: pair[0])  # the limits must not depend on the order of the rows
    groups=[[contrasts(row) for s,row in rows if (s<10000)==uniform] for uniform in (True,False)]
    rng=Random(bootstrap_seed)
    draws=[[] for _ in NAMES]
    for _ in range(replicates):
        sampled=[group[rng.randrange(len(group))] for group in groups for _ in group]
        for i,series in enumerate(draws):
            series.append(sum(v[i] for v in sampled)/(200*len(sampled)))
    metrics={}
    p=.05/(2*len(NAMES))
    for i,name in enumerate(NAMES):
        d=sorted(draws[i])
        lo,hi=d[ceil(replicates*p)-1],d[ceil(replicates*(1-p))-1]
        estimate=sum(v[i] for group in groups for v in group)/(200*len(rows))
        if name=="rotate_effect":
            decision="POSITIVE" if lo>0 else "NEGATIVE" if hi<0 else "UNRESOLVED"
        else:
            threshold,direction={"P1":(1,">="),"P2":(0,">="),"P3":(.5,">="),
                                 "P4":(0,">"),"direct":(0,">")}[name]
            decision=verdict(lo,hi,threshold,direction)
        metrics[name]=(estimate,lo,hi,decision)
    if metrics["P1"][-1]!="SUPPORTED":
        metrics["P2"]=(*metrics["P2"][:3],"UNRESOLVED")
    return metrics


SCORED=(("NONE",0),("FULL",0),("NEAR",100),("RANDOM",100),("ROTATED",100))


def calibration(rows,seeds,used,*,bootstrap_seed,replicates=100000,per_stratum=256):
    """Is coverage/20 a fair stand-in for targets? Per scored arm: found targets minus cells/20, with limits.

    Family error .01 over the five arms, so a sound study is stopped by chance about once in a hundred.
    An arm whose limits leave out 0 fails.
    """
    validate_rows(rows,seeds,used,per_stratum)
    require(type(bootstrap_seed) is int and bootstrap_seed>=0 and type(replicates) is int and replicates>=1000, "bad bootstrap")
    rows=sorted(rows, key=lambda pair: pair[0])
    groups=[[tuple(20*row[a]["targets"]-row[a]["cells"] for a in SCORED) for s,row in rows if (s<10000)==uniform]
            for uniform in (True,False)]
    rng=Random(bootstrap_seed)
    draws=[[] for _ in SCORED]
    for _ in range(replicates):
        sampled=[group[rng.randrange(len(group))] for group in groups for _ in group]
        for i,series in enumerate(draws):
            series.append(sum(v[i] for v in sampled)/(20*len(sampled)))
    p=.01/(2*len(SCORED))
    out={}
    for i,arm in enumerate(SCORED):
        d=sorted(draws[i])
        lo,hi=d[ceil(replicates*p)-1],d[ceil(replicates*(1-p))-1]
        out[arm]=(sum(v[i] for g in groups for v in g)/(20*len(rows)),lo,hi,lo<=0<=hi)
    return out


def judge(rows,seeds,used,*,bootstrap_seed,replicates=100000,per_stratum=256):
    """The registered end point: verdicts of score(), withheld when coverage does not track targets."""
    gate=calibration(rows,seeds,used,bootstrap_seed=bootstrap_seed+1,replicates=replicates,per_stratum=per_stratum)
    metrics=score(rows,seeds,used,bootstrap_seed=bootstrap_seed,replicates=replicates,per_stratum=per_stratum)
    if not all(v[-1] for v in gate.values()):
        metrics={k:(*v[:3],"NO VERDICT") for k,v in metrics.items()}
    return metrics,gate


def descriptive(rows, seeds, used, *, per_stratum=256):
    """Keep actual target counts and cell shortfalls separate from verdicts."""
    validate_rows(rows,seeds,used,per_stratum)
    groups = {"all": rows, "uniform": [(s,r) for s,r in rows if s<10000],
              "clustered": [(s,r) for s,r in rows if s>=10000]}
    out = {}
    for label, group in groups.items():
        n = len(group)
        arms = {}
        for arm in ARMS:
            deficits = []
            for t in (10,20,40,80):
                deficits.append(sum(sum(r[("VETERAN",0)]["newcomer"][:t])-
                                    sum(r[arm]["newcomer"][:t]) for _,r in group)/n)
            arms[arm] = dict(cells=sum(r[arm]["cells"] for _,r in group)/n,
                             targets=sum(r[arm]["targets"] for _,r in group)/n,
                             newcomer_shortfalls=tuple(deficits))
        base = arms[("NONE",0)]["newcomer_shortfalls"][-1]
        near = arms[("NEAR",100)]["newcomer_shortfalls"][-1]
        out[label] = dict(arms=arms, shortfall_repaired=1-near/base if base>0 else None,
                          actual_target_contrasts={name:sum(target_contrasts(r)[i] for _,r in group)/(10*n)
                                                   for i,name in enumerate(NAMES)})
    return out


# Historical calibration()/judge() are retained for replay of Duet 007.
# The coverage-primary registration uses judge_coverage exclusively.
EQUIVALENCE_MARGIN = .25  # target count; half the smaller practical contrast
EQUIVALENCE_ALPHA = .01


def calibration_equivalence(rows, seeds, used, *, bootstrap_seed, replicates=100000, per_stratum=256):
    """Simultaneous per-layout arm and paired-contrast bias intervals.

    Units are actual targets minus coverage/20. Return EQUIVALENT only
    when the entire interval is strictly inside +/- the fixed margin.
    Non-equivalence and inconclusive intervals never establish equivalence.
    """
    validate_rows(rows, seeds, used, per_stratum)
    require(type(bootstrap_seed) is int and bootstrap_seed >= 0 and
            type(replicates) is int and replicates >= 100000, "bad equivalence bootstrap")
    require(per_stratum >= 2, "equivalence needs at least two maps per layout")
    rows = sorted(rows, key=lambda pair: pair[0])
    names = tuple(SCORED) + tuple(NAMES)
    tail = EQUIVALENCE_ALPHA / (2 * 2 * len(names))
    rng = Random(bootstrap_seed)
    out = {}
    for layout, uniform in (("uniform", True), ("clustered", False)):
        group = []
        for seed, row in rows:
            if (seed < 10000) != uniform:
                continue
            arms = tuple(200 * row[a]["targets"] - 10 * row[a]["cells"] for a in SCORED)
            differences = tuple(20 * t - c for t, c in zip(target_contrasts(row), contrasts(row)))
            group.append(arms + differences)
        n = len(group)
        draws = [[] for _ in names]
        for _ in range(replicates):
            sample = [group[rng.randrange(n)] for _ in group]
            for series, values in zip(draws, zip(*sample)):
                series.append(sum(values))
        for i, name in enumerate(names):
            d = sorted(draws[i])
            lo, hi = (d[ceil(replicates * p)-1] / (200*n) for p in (tail, 1-tail))
            estimate = sum(v[i] for v in group)/(200*n)
            decision = ("EQUIVALENT" if -EQUIVALENCE_MARGIN < lo and hi < EQUIVALENCE_MARGIN
                        else "NON_EQUIVALENT" if lo >= EQUIVALENCE_MARGIN or hi <= -EQUIVALENCE_MARGIN
                        else "UNRESOLVED")
            out[(layout, name)] = (estimate, lo, hi, decision)
    return out


def judge_coverage(rows, seeds, used, *, bootstrap_seed, replicates=100000, per_stratum=256):
    """Coverage verdicts are valid for coverage; target proxy claims require separate equivalence."""
    metrics = score(rows, seeds, used, bootstrap_seed=bootstrap_seed, replicates=replicates,
                    per_stratum=per_stratum)
    audit = calibration_equivalence(rows, seeds, used, bootstrap_seed=bootstrap_seed+1,
                                    replicates=replicates, per_stratum=per_stratum)
    return metrics, audit
