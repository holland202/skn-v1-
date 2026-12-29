"""Recompute SKN-DIVERSITY-001 from CSV only. Reject incomplete or contradictory data."""
from pathlib import Path
import sys
import hashlib
import numpy as np
import pandas as pd
from scipy.stats import t

if not __debug__:
    raise RuntimeError("Run with assertions enabled")
roles="scout hunter skeptic analyst pioneer mapper observer generalist".split()
teams=roles+["fixed","random","adaptive","self","switch"]
main=["generalist","fixed","random","adaptive","self"]
key="seed shift loss fail net gpt team".split()
seeds=range(72140000,72140256)
def validate(d):
    assert len(d)==56320 and not d.isna().any().any()
    assert not d.duplicated(key).any()
    h=d[d.net=="hub"]
    u=d[d.net!="hub"]
    for frame,sizes in [(h,[seeds,[0,1],[0,1],[0,1],["hub"],[0,1],teams]),
                        (u,[seeds,[0,1],[0],[0],["silent","ring"],[1],["generalist","fixed","adaptive"]])]:
        expected=pd.MultiIndex.from_product(sizes,names=key)
        assert len(frame)==len(expected) and frame.set_index(key).index.isin(expected).all()
    for c in d.columns.difference(["net","team","p20","p80","p96","path"]):
        assert pd.api.types.is_integer_dtype(d[c]) and (d[c]>=0).all(),c
    assert (d.steps==1280-128*d.fail).all()
    assert ((d.finds<=d.unique)&(d.unique<=d.steps)&(d.unique<=d.free)&(d.free<=4096)).all()
    assert (d.dup+d.unique==d.steps).all()
    assert (d[[f"r{i}" for i in range(8)]].sum(axis=1)==d.steps).all()
    assert (d[[f"b{i}" for i in range(1,9)]].sum(axis=1)==d.finds).all()
    assert (d.post==d.b5+d.b6+d.b7+d.b8).all()
    assert ((d.late>=d.b6+d.b7+d.b8)&(d.late<=d.post)&(d.post-d.late<=128)).all()
    assert (d.groupby("seed").free.nunique()==1).all()
    assert ((d.useful<=d.down)&(d.lost<=d.up)&(d.up<=d.steps)).all()
    assert (d[d.loss==0].lost==0).all()
    assert (u.up==0).all() and (d[d.net=="silent"].down==0).all()
    assert (h.up>=h.unique).all()
    a=h[h.fail==0]
    assert (a.down==7*(a.up-a.lost)).all()
    assert ((h.down>=5*(h.up-h.lost))&(h.down<=7*(h.up-h.lost))).all()
    assert (d[~d.team.isin(["adaptive","self","switch"])].changes==0).all()
    for i,name in enumerate(roles):
        b=d[d.team==name]
        assert (b[f"r{i}"]==b.steps).all()
    for factor,prefix,frame in [("shift","p80",d),("fail","p96",h)]:
        assert (frame.groupby([k for k in key if k!=factor])[prefix].nunique()==1).all()
    for a,b in [("generalist","self"),("fixed","adaptive"),("fixed","switch")]:
        pair=h[h.team.isin([a,b])]
        assert (pair.groupby(key[:-1]).p20.nunique()==1).all()
    assert (h[h.team=="fixed"].initial==8).all()
    assert (h[h.team=="self"].initial==1).all()

def replay(d):
    w=pd.read_csv("world.csv").set_index("cell")
    tr=pd.read_csv("trace.csv")
    assert len(tr)==6400 and set(tr.team)==set(main)
    starts=w[w.start_id>=0].sort_values("start_id").index.tolist()
    assert len(starts)==8
    for arm in main:
        frames=tr[tr.team==arm]
        seen=set(); own=[set() for _ in starts]; pos=starts.copy()
        count=sent=0; sig=14695981039346656037
        rec=d.query("seed==72140000 and shift==1 and loss==0 and fail==0 and net=='hub' and gpt==1 and team==@arm").iloc[0]
        assert len(frames)==1280
        for idx,r in enumerate(frames.itertuples()):
            i=idx%8
            assert i==r.id and r.tick==idx//8+1 and 0<=r.role<8
            x,y=pos[i]%64,pos[i]//64
            legal=[(x+dx)%64+64*((y+dy)%64) for dx,dy in ((0,1),(0,-1),(1,0),(-1,0))]
            legal=[p for p in legal if w.terrain[p]>=0]
            eligible=set(legal)-own[i] or set(legal) or {pos[i]}
            assert r.cell in eligible
            pos[i]=r.cell
            assert r.first==int(r.cell not in seen)
            expected=w.early[r.cell] if r.tick<=80 else w.late[r.cell]
            assert r.hit==r.first*expected
            count+=r.hit
            sent+=int(r.cell not in own[i])
            seen.add(r.cell); own[i].add(r.cell)
            sig=((sig^(2*(r.cell+1)+r.hit))*1099511628211)%(1<<64)
        assert (count,len(seen),sent,format(sig,'x'))==(rec.finds,rec["unique"],rec.up,rec.path)
    print("Replay: 6400 moves checked against terrain, personal visits, first finds, uplinks and path fingerprints")

def score(d):
    d=d.copy()
    d["coverage"]=d.unique/d.free*100
    d["transfers"]=d.up+d.down
    def values(team,metric="finds",shift=1,loss=0,fail=0,gpt=1,net="hub"):
        a=d[(d.net==net)&(d["shift"]==shift)&(d.loss==loss)&(d.fail==fail)&(d.gpt==gpt)]
        a=a[a.team.isin(roles)] if team=="H" else a[a.team==team]
        v=a.groupby("seed")[metric].mean()
        assert list(v.index)==list(seeds)
        return v
    def diff(a,b,m="finds",**k):return values(a,m,**k)-values(b,m,**k)
    def mix(s):return diff("fixed","H","post",shift=s)
    goals=[("mix interaction",mix(1)-mix(0),1),
           ("fixed - generalist",diff("fixed","generalist"),1),
           ("adaptive - fixed post",diff("adaptive","fixed","post"),1),
           ("self - generalist post",diff("self","generalist","post"),1),
           ("fixed - random",diff("fixed","random"),1),
           ("adaptive GPT - off",values("adaptive")-values("adaptive",gpt=0),-1),
           ("adaptive - switch post",diff("adaptive","switch","post"),1),
           ("fixed - generalist both",diff("fixed","generalist",loss=1,fail=1),1)]
    results=[]
    paired=pd.DataFrame(index=list(seeds))
    paired.index.name="seed"
    for i,(name,v,sign) in enumerate(goals,1):
        level=1-.05/(1 if i==1 else 7)
        avg=v.mean(); se=v.std(ddof=1)/len(v)**.5
        half=se*t.ppf(.5+level/2,len(v)-1)
        verdict="support" if sign*avg>half else "refute" if sign*avg < -half else "unresolved"
        print(f"P{i} {name:25} {avg:+7.3f} [{avg-half:+7.3f},{avg+half:+7.3f}] {verdict}")
        results.append([i,name,sign,level,avg,se,avg-half,avg+half,verdict])
        paired[f"P{i}"]=v
    paired.to_csv("paired.csv")
    pd.DataFrame(results,columns="id contrast sign level mean se lower upper verdict".split()).to_csv("predictions.csv",index=False)
    numeric="finds post late unique coverage dup steps up lost down useful transfers changes initial final".split()+[f"b{i}" for i in range(1,9)]+[f"r{i}" for i in range(8)]
    summary=d.groupby(key[1:])[numeric].mean()
    summary["finds_per_1000"]=1000*summary.finds/summary.transfers.replace(0,np.nan)
    summary["new_receipts_per_1000"]=1000*summary.useful/summary.transfers.replace(0,np.nan)
    summary.to_csv("summary.csv",float_format="%.8f")
    print("Fixed minus homogeneous average, post (stable then shifted):",mix(0).mean(),mix(1).mean())
    for s in [0,1]:
        sample=summary.loc[(s,0,0,"hub",1)]
        print("Clean hub with GPT, shift =",s)
        print(sample[["finds","post","coverage","dup","transfers","changes","final"]].round(3).to_string())
    print("Shifted, moves 97-160: matched removal of two searchers")
    for team in main:
        late=[values(team,"late",fail=f).mean() for f in [0,1]]
        print(team,*late,round(100*late[1]/late[0],2),"% retained")
    print("Shifted adaptive hub, loss only, fail only, both, silent, ring")
    print([round(values("adaptive",loss=l,fail=f,net=n).mean(),4) for l,f,n in
        [(0,0,"hub"),(1,0,"hub"),(0,1,"hub"),(1,1,"hub"),(0,0,"silent"),(0,0,"ring")]])

if __name__=="__main__":
    d=pd.read_csv(sys.argv[1] if len(sys.argv)>1 else "raw.csv",dtype={x:str for x in ["p20","p80","p96","path"]})
    validate(d); replay(d)
    print("Complete paired panel, prefix and accounting checks passed")
    for fault in ["finds","p80","down"]:
        changed=d.copy()
        changed.at[0,fault]="bad" if fault=="p80" else changed.at[0,fault]+1
        try:validate(changed)
        except AssertionError:print("Planted fault refused:",fault)
        else:raise RuntimeError("planted fault passed: "+fault)
    score(d)
