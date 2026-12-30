"""Independent DEV audit of sealed Duet v2. No confirmation seeds or beacon.
Imports mutant definitions, not Duet's run_all/checker; performs own comparisons.
"""
import argparse,csv,dataclasses,gzip,hashlib,json,math,statistics,struct,sys
from collections import Counter
from pathlib import Path

p=argparse.ArgumentParser()
p.add_argument("--sealed",type=Path,required=True)
p.add_argument("--reference",type=Path,required=True)
p.add_argument("--output",type=Path,required=True)
args=p.parse_args()
sealed,reference,output=(x.resolve() for x in (args.sealed,args.reference,args.output))
output.mkdir(parents=True,exist_ok=True)
sha=lambda b:hashlib.sha256(b).hexdigest()
manifest={n.removeprefix("./"):h for h,n in (l.split(maxsplit=1) for l in (sealed/"SHA256SUMS").read_text().splitlines())}
assert len(manifest)==19 and all(sha((sealed/n).read_bytes())==h for n,h in manifest.items())
assert sha((reference/"skn_ref_pure.py").read_bytes())=="84162b404361bcde75a9bab6f78d9fd8f3eb6fefe0c2a23afd4a0529feccc6ae"
assert sha((reference/"TRACE_SHA256.txt").read_bytes())=="bdf1f3706482e4dff616aed835640e895e726d41b962e32166b94e37c1b2a770"
assert sha((sealed/"at_vectors.json").read_bytes())=="0bae18f4e10b2024ae112bb3cc66018f1ecc9170bc54de51418a1dc9ac1361e6"

sys.path[:0]=[str(sealed/"engine"),str(reference)]
import skn_primary as sp
import skn_tapes as st
import skn_ref_pure as ref
import test_gemini_at as mutants
from fixtures import toy_tape
import skn_score as score

def dense(spec):
    rows=[[float.fromhex(spec["default"])]*128 for _ in range(20)]
    for l,i,v in spec["set"]: rows[l][i]=float.fromhex(v)
    return rows

def evaluate(v,cls,master):
    """Independent adapter: observe recorded state/decision trace, captured actual wire;
    fixture endpoint_values hook only for the truth assertion (not claim of step_sums coverage).
    """
    wrong=[]
    def check(kind,where,got,want):
        if got!=want:wrong.append(dict(kind=kind,where=where,actual=got,expected=want))
    if v.get("kind")=="landscape":
        t=toy_tape("independent AT landscape",st.REV1,victims={},shifts=False)
        t.phi0=dense(v["landscape"])
        if v["shift"]:
            shifted=dense(v["shift"])
            t.shifts={2:(v["shift"]["loci"],[shifted[l] for l in v["shift"]["loci"]])}
        land=cls.Land(t,st.REV1);land.shift(2)
        for x,expected in v["expect"]:check("truth",x,float(land.value(x)).hex(),expected)
        return wrong
    if v.get("kind")=="frame":
        x,f,tm,ts,orig,sender=v["fields"]
        key=sp.swarm_key(int(v["master"]))
        assert key.hex()==v["key"]
        e=cls(toy_tape("independent AT frame",st.REV1),"A1")
        got=e.encode(sp.Claim(x,float.fromhex(f),tm,ts,orig,sender),key)
        check("frame",sender,got.hex(),v["expect"])
        return wrong
    cells={int(t):row for t,row in v["cells"].items()}
    def column(k,default,conv):
        return [[conv(q) for q in cells[t][k]] if t in cells else [default]*16 for t in range(1,201)]
    shifts={}
    for key,s in v["shifts"].items():
        full=dense(s);shifts[int(key)]=(s["loci"],[full[l] for l in s["loci"]])
    tape=st.Tape("independent AT "+v["id"],dense(v["landscape"]),shifts,
        column("u_glitch",.99,float.fromhex),column("z_gauss",0.,float.fromhex),column("u_unif",.5,float.fromhex),
        {int(t):list(s) for t,s in v["victims"].items()},column("fallback",0,int),[0]*16,column("flips",0,int),master=master)
    sent={}
    def channel(t,i,frames):
        sent[t,i]=[f.hex() for f in frames]
        raw=v["delivered"].get(f"{t}:{i}")
        arrivals=list(frames) if raw is None else [bytes.fromhex(f) for f in raw]
        return arrivals[::-1] if v["reverse_delivery"] else arrivals
    e=cls(tape,v["arm"],st.REV1,channel=channel,strict=not v["delivered"])
    e.t=v["first_step"]-1;e.next_inst=v["next_instance"]
    e.agents=[sp.Agent(i,x,None if f is None else float.fromhex(f),tm,orig,stag,bool(pending))
              for i,x,f,tm,orig,stag,pending in v["agents_before"]]
    truths={}
    while e.t<v["last_step"]:
        e.step()
        truths[e.t]={i:float(f).hex() for i,f in e.endpoint_values().items()}
    states,decisions={},{}
    intval=lambda s:None if s=="-" else int(s)
    for line in e.trace:
        row=line.split();t,i=map(int,row[1:3])
        if row[0]=="S":
            states[t,i]=[int(row[3]),int(row[4]),None if row[5]=="-" else row[5],intval(row[6]),intval(row[7]),int(row[8]),int(row[9])]
        elif row[0]=="R":
            decisions[t,i]=[row[3],intval(row[4]),int(row[5])]
    for w in v["expect"]:
        k=w["kind"];where={key:val for key,val in w.items() if key not in ("kind","value")}
        if k=="state":got=states.get((w["after"],w["slot"]))
        elif k=="decision":got=decisions.get((w["step"],w["slot"]))
        elif k=="truth":got=truths[w["after"]].get(w["slot"])
        elif k=="bytes":got=[e.tx_bytes,e.rx_bytes]
        elif k=="rx":got=e.rx_bytes
        elif k=="dropped":got=e.dropped
        elif k=="sent":
            sender=bytes.fromhex(w["value"])[13]
            match=[val for val in sent.get((w["step"],w["receiver"]),()) if bytes.fromhex(val)[13]==sender]
            got=match[0] if len(match)==1 else match
        else:raise ValueError(k)
        check(k,where,got,w["value"])
    return wrong

doc=json.loads((sealed/"at_vectors.json").read_bytes())
assert len(doc["vectors"])==30
results=[]
classes=[("INTACT",mutants.Base)]+[(mutants.NAMES[id(cls)],cls) for cls,_,_ in mutants.CLAIMS]
assert len(classes)==52 and len({name for name,cls in classes})==52
for name,cls in classes:
    row={"name":name,"mismatch_vectors":[],"harness_error_vectors":[],"crash_vectors":[],"details":{}}
    for v in doc["vectors"]:
        try:
            wrong=evaluate(v,cls,int(doc["master"]))
            if wrong:
                row["mismatch_vectors"].append(v["id"]);row["details"][v["id"]]=wrong
        except sp.HarnessError as e:
            row["harness_error_vectors"].append(v["id"]);row["details"][v["id"]]=str(e)
        except Exception as e:
            row["crash_vectors"].append(v["id"]);row["details"][v["id"]]=repr(e)
    results.append(row)
(output/"MUTANT_MATRIX.json").write_text(json.dumps(results,indent=2)+"\n")
intact=results[0]
assert not any(intact[k] for k in ("mismatch_vectors","harness_error_vectors","crash_vectors")),intact
actual=[r for r in results[1:] if r["mismatch_vectors"]]
stopped=[r for r in results[1:] if not r["mismatch_vectors"] and r["harness_error_vectors"]]
uncaught=[r["name"] for r in results[1:] if not r["mismatch_vectors"] and not r["harness_error_vectors"]]
crashes=[(r["name"],r["crash_vectors"]) for r in results if r["crash_vectors"]]
print("Independent mutant matrix: actual mismatch",len(actual),"HarnessError only",len(stopped),"uncaught",uncaught,"crashes",crashes,flush=True)
# Compare vector coverage to unchanged receipt from Duet's own suite.
duet={}
for ln in (sealed/"results/test_gemini_at.txt").read_text().splitlines():
    if ln.startswith("ok   ") and ": " in ln:
        name,vecs=ln[5:].split(": ",1);duet[name]=set(vecs.split(", "))
diff=[]
for r in results[1:]:
    observed=set(r["mismatch_vectors"]+r["harness_error_vectors"])
    if observed!=duet.get(r["name"],set()):
        diff.append(dict(name=r["name"],only_independent=sorted(observed-duet.get(r["name"],set())),only_duet=sorted(duet.get(r["name"],set())-observed)))
print("coverage set differences",diff,flush=True)
# Reproduce 240 v2 episodes from exactly the dev tapes and compare with unchanged reference.
def ledger(path):
    raw=path.read_bytes()
    assert raw.endswith(b"\n")
    out={}
    for line in raw.splitlines():
        h,b=line.split(b" ",1);assert sha(b).encode()==h
        row=json.loads(b);k=(row["seed"],row["arm"]);assert k not in out;out[k]=row
    assert set(out)=={(s,f"A{a}") for s in range(20) for a in range(6)}
    return out
primary_ledgers={"rev1":ledger(sealed/"results/dev_v2.jsonl"),
                 "noglitch":ledger(sealed/"results/dev_v2_noglitch.jsonl")}
tape_manifest={name:h for h,name in map(str.split,(reference/"TAPE_SHA256.txt").read_text().splitlines())}
trace_manifest={name:h for h,name in map(str.split,(reference/"TRACE_SHA256.txt").read_text().splitlines())}
rows=[]
for seed in range(20):
    name=f"dev-seed-{seed:02}"
    raw=gzip.decompress((reference/"tapes"/(name+".txt.gz")).read_bytes())
    assert sha(raw)==tape_manifest[name]
    rt=ref.parse_tape(raw);pt=st.make_tape(seed);assert pt.digest()==sha(raw)
    for regime in ("rev1","noglitch"):
        cfg=st.REV1 if regime=="rev1" else dataclasses.replace(st.REV1,p_glitch=0)
        rinput=rt if regime=="rev1" else dataclasses.replace(rt,glitch={t:(0.5,)*16 for t in range(1,201)})
        for arm in sp.ARMS:
            a=int(arm[1]);wire=hashlib.sha256()
            def capture(t,i,frames):
                for f in frames:wire.update(struct.pack(">HBB",t,f[13],i)+f)
                return frames
            ep=sp.Engine(pt,arm,cfg,channel=capture,strict=True).run()
            pb=("\n".join(ep.trace)+"\n").encode()
            rb,rs=ref.run(rinput,a)
            old=primary_ledgers[regime][seed,arm]
            if regime=="rev1":assert sha(rb)==trace_manifest[f"{name}-{arm}.txt"] and rb==(reference/"results"/f"{name}-{arm}.txt").read_bytes()
            row=dict(regime=regime,seed=seed,arm=arm,tape_sha256=sha(raw),trace_sha256=sha(pb),
                     trace_match=pb==rb,ledger_trace_match=sha(pb)==old["trace"],fitness_match=ep.f_bar()==rs["mean_fitness"]==old["f_bar"],
                     wire_match=wire.hexdigest()==rs["frame_sha256"],query_cells_match=set(ep.sensor.calls)=={(t,i) for t in range(1,201) for i in range(16)} and set(ep.sensor.calls.values())=={1},
                     query_total_match=ep.queries()==rs["queries"]==3200,bytes_match=ep.tx_bytes==ep.rx_bytes==rs["tx_bytes"]==rs["rx_bytes"]==old["tx"],no_drops=not ep.dropped)
            rows.append(row)
with (output/"V2_PARITY.csv").open("w",newline="") as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
all_pass=sum(all(row[k] is True for k in ("trace_match","ledger_trace_match","fitness_match","wire_match","query_cells_match","query_total_match","bytes_match","no_drops")) for row in rows)
assert all_pass==240
summary=dict(intact_vectors=30,mutants=51,mutants_with_actual_mismatch=len(actual),mutants_with_harness_error_only=len(stopped),uncaught=uncaught,crashes=crashes,
             coverage_set_differences=diff,exact_v2_episodes=all_pass,trace_lines=240*3236)
(output/"SUMMARY.json").write_text(json.dumps(summary,indent=2)+"\n")
print(summary,flush=True)
