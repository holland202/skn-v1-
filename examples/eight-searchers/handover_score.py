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


def verdict(lo,hi,threshold,direction):
    if direction==">=":
        return "SUPPORTED" if lo>=threshold else "REFUTED" if hi<threshold else "UNRESOLVED"
    return "SUPPORTED" if lo>threshold else "REFUTED" if hi<=threshold else "UNRESOLVED"


def score(rows,seeds,used,*,bootstrap_seed,replicates=100000,per_stratum=256):
    validate_rows(rows,seeds,used,per_stratum)
    require(type(bootstrap_seed) is int and bootstrap_seed>=0 and type(replicates) is int and replicates>=240, "bad bootstrap")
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
