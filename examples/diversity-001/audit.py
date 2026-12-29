"""Second calculation from archived CSVs using only Python's standard library.
A self-check, not a second simulator or independent peer review.
"""
import csv, gzip, math, statistics, hashlib
from pathlib import Path
if not __debug__:raise RuntimeError("Assertions are required")

# For df=255, integrate the density under x=sqrt(df)*tan(angle).
# The central probability equals integral cos^254 from 0 to angle / integral to pi/2.
def prob(x):
    a=math.atan(x/math.sqrt(255))
    y,z=a,math.pi/2
    for n in range(2,255,2):
        y=(math.sin(a)*math.cos(a)**(n-1)+(n-1)*y)/n
        z*=(n-1)/n
    return y/z

def verify(vectors,filename,main):
    reported=list(csv.DictReader(open(filename)))
    assert len(vectors)==len(reported)
    for j,(v,r) in enumerate(zip(vectors,reported),1):
        assert len(v)==256 and int(r["id"])==j
        m=statistics.mean(v);se=statistics.stdev(v)/16
        lo,hi=map(float,[r["lower"],r["upper"]])
        p=(.95 if j==1 else 1-.05/7) if main else .99
        assert abs(m-float(r["mean"]))<1e-10
        assert abs((hi+lo)/2-m)<1e-10 and hi>lo
        assert abs(prob((hi-m)/se)-p)<1e-9
        verdict="unresolved"
        if not main and j==5:
            if -3<lo and hi<3:verdict="support"
            if hi< -3 or lo>3:verdict="refute"
        elif hi<0 or lo>0:
            verdict="support" if (m<0)==(main and j==6) else "refute"
        assert verdict==r["verdict"]
    print(filename,len(reported),"paired estimates, interval coverages and verdicts verified")

def audit():
    with gzip.open("raw.csv.gz","rb") as f:
        assert hashlib.sha256(f.read()).hexdigest()=="2011dfda9a64c221aa7fde16503cbd8b17d2e82605d5246a88181c2718eca544"
    assert hashlib.sha256(Path("confirm.csv").read_bytes()).hexdigest()=="4419774ee15f80b9618ae45d987cda48442517c65c56b6fbd6b7e97e77f81a38"
    cells={}
    with gzip.open("raw.csv.gz","rt") as f:
        for n,r in enumerate(csv.DictReader(f),1):
            if r["net"]!="hub":continue
            key=(int(r["seed"]),r["team"],int(r["shift"]),int(r["gpt"]),int(r["fail"]),int(r["loss"]))
            assert key not in cells
            blocks=[int(r[f"b{i}"]) for i in range(1,9)]
            cells[key]=(sum(blocks),sum(blocks[4:]))
    assert n==56320 and len(cells)==53248
    homogeneous="generalist scout mapper hunter pioneer analyst skeptic observer".split()
    panel=[]
    for seed in range(72140000,72140256):
        def value(team,post=0,shift=1,gpt=1,stress=0):
            return cells[seed,team,shift,gpt,stress,stress][post]
        def edge(shift):
            return value("fixed",1,shift)-sum(value(a,1,shift) for a in homogeneous)/8
        panel.append([edge(1)-edge(0),value("fixed")-value("generalist"),
                      value("adaptive",1)-value("fixed",1),value("self",1)-value("generalist",1),
                      value("fixed")-value("random"),value("adaptive")-value("adaptive",gpt=0),
                      value("adaptive",1)-value("switch",1),value("fixed",stress=1)-value("generalist",stress=1)])
    verify(list(zip(*panel)),"predictions.csv",True)
    cells={}
    for row in csv.DictReader(open("confirm.csv")):
        cells[int(row["seed"]),row["arm"]]=sum(int(row[f"b{i}"]) for i in range(1,9))
    assert len(cells)==2048
    pairs=[("mapper","adaptive"),("mapper","gentle_mapper"),("adaptive_map","adaptive"),
           ("mapper","adaptive_map"),("mapper","mapper_nogpt")]
    verify([[cells[s,a]-cells[s,b] for s in range(72150000,72150256)] for a,b in pairs],"followup_scores.csv",False)
    # Check the timing and counts of role changes for both sets of illustrated walks.
    for file in ["trace.csv","confirm_trace.csv"]:
        history={}
        for r in csv.DictReader(open(file)):
            team,i=r["team"],int(r["id"])
            tick=int(r["tick"]);role=int(r["role"])
            events=history.setdefault((team,i),[])
            assert tick==len(events)+1
            if events and (tick-1)%20:assert role==events[-1][0]
            if events and (tick-1)%20==0 and team in ("adaptive","self","adaptive_map"):
                estimates=[(2+sum(h for k,h in events if k==j))/(10+sum(k==j for k,h in events)) for j in range(8)]
                assert estimates[role]==max(estimates)
            events.append((role,int(r["hit"])))
        assert all(len(l)==160 for l in history.values())
        print(file,len(history)*160,"agent moves checked for role timing and adaptive choices")
if __name__=="__main__":audit()
