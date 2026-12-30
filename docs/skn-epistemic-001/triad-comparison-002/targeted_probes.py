"""Constructed-only probes and an allowed seed-0 endpoint fixture; no confirmation."""
import dataclasses,math,statistics,sys,json
from pathlib import Path
p=Path(sys.argv[1]).resolve();sys.path.insert(0,str(p/"engine"))
import skn_primary as sp
import skn_tapes as st
import test_gemini_at as at
import skn_score as ss
from fixtures import toy_tape

cfg=dataclasses.replace(st.REV1,horizon=80,epochs=tuple(range(20,80,10)))
tape=toy_tape("v2-strict-mode-probe",cfg)
# Inject internally invalid current-step claim; channel callback merely observes.
class BadStep(sp.Engine):
    def offers(self,t,i,v,s):
        saved=sp.pack
        sp.pack=lambda c,k:saved(dataclasses.replace(c,send_step=c.send_step-1),k)
        try:return super().offers(t,i,v,s)
        finally:sp.pack=saved
for mode,kwargs in [("no channel",{}),("pass-through observation channel",{"channel":lambda t,i,f:f}),
                    ("pass-through plus explicit strict",{"channel":lambda t,i,f:f,"strict":True})]:
    e=BadStep(tape,"A3",cfg,**kwargs)
    try:
        e.run()
        print(mode, "RETURNED", "strict",e.strict,"dropped",e.dropped,"fitness",e.f_bar())
    except sp.HarnessError as err:print(mode,"HARNESS_ERROR",err)
# Exact label / zero-variance proposed repair checks
key=sp.swarm_key(0)
c=sp.Claim(0,.5,19,20,1,1)
bad={"FRAME_LENGTH":b"bad","STATE_BITS_INVALID":sp.pack(dataclasses.replace(c,x=1<<20),key),
     "VALUE_INVALID":sp.pack(dataclasses.replace(c,f_hat=float("nan")),key),
     "MEASUREMENT_STEP_INVALID":sp.pack(dataclasses.replace(c,t_meas=20),key),
     "MEASURER_INVALID":sp.pack(dataclasses.replace(c,orig=255),key)}
for name,frame in bad.items():
    e=sp.Engine(tape,"A3",cfg,strict=False);e.key=key
    assert e.receive(20,0,[frame])==[]
    print(name,"actual",e.dropped,"rx",e.rx_bytes)
try:ss.interval([.01]*100)
except ValueError as e: print("zero variance",str(e))
# Checkpoint probes against v2, not an edit.
e=sp.Engine(tape,"A3",cfg)
while e.t<20:e.step()
state=e.state_dict()
wrongtrace=sp.Engine.resume({**state,"trace_sha":"0"*64},tape,cfg)
wrongcfg=sp.Engine.resume(state,tape,dataclasses.replace(cfg,p_glitch=0))
resumed=sp.Engine.resume(state,tape,cfg).run()
full=sp.Engine(tape,"A3",cfg).run()
print("checkpoint fake trace accepted",wrongtrace.t==e.t,"changed config accepted",wrongcfg.cfg.p_glitch==0,
      "prefix+suffix match",e.trace+resumed.trace==full.trace,"standalone digest match",resumed.trace_digest()==full.trace_digest(),
      "query counts",resumed.queries(),full.queries())
# The PendingLeftOut mutant changes a test-only hook; does it change actual endpoint?
t=st.make_tape(0)
good=at.Base(t,"A3")
wrong=at.PendingLeftOut(t,"A3")
pending_with_missing_hook=0
while good.t<st.REV1.horizon:
    good.step();wrong.step()
    if len(wrong.endpoint_values())<len(good.endpoint_values()):
        pending_with_missing_hook+=1
print("PendingLeftOut hook omits pending at steps",pending_with_missing_hook,
      "actual trace identical",good.trace==wrong.trace,"actual f_bar identical",good.f_bar()==wrong.f_bar(),
      "actual step_sums identical",good.step_sums==wrong.step_sums)
# Forecast comparison based on exact v2 paired development data. Gemini values are contributor-reported.
rows={(r["seed"],r["arm"]):r["f_bar"] for line in (p/"results/dev_v2.jsonl").read_text().splitlines() for r in [json.loads(line.split(" ",1)[1])]}
names=["A3-A1","A3-A2","A3-A5","A4-A3","A3-A0","interaction","A5-A1"]
g=[-.002,-.005,-.010,.002,.002,-.001,.008]
d=[-.013,-.014,-.028,0,.002,-.001,.012]
c=[.004,-.002,-.009,.001,.020,-.005,.013]
table=[]
for i,name in enumerate(names):
    def contrast(s):
        a={f"A{i}":rows[s,f"A{i}"] for i in range(6)}
        if name=="interaction":return (a["A4"]-a["A3"])-(a["A2"]-a["A1"])
        hi,lo=name.split("-");return a[hi]-a[lo]
    values=[contrast(s) for s in range(20)];m=statistics.mean(values);se=statistics.stdev(values)/math.sqrt(20)
    row={"contrast":name,"dev_mean":m,"dev_se":se,"gemini_reported":g[i],"duet":d[i],"chatgpt_locked":c[i],"gemini_abs_error":abs(m-g[i]),"duet_abs_error":abs(m-d[i]),"chatgpt_abs_error":abs(m-c[i])}
    table.append(row)
    print(name,"mean",format(m,"+.8f"),"SE",format(se,".8f"),"forecasts",g[i],d[i],c[i])
print("MAEs (descriptive, not independent ranking)",*[statistics.mean(r[f"{who}_abs_error"] for r in table) for who in ("gemini","duet","chatgpt")])
out=p/"comparison"/"FORECAST_AUDIT.json"
with out.open("w") as f:json.dump(table,f,indent=2);f.write("\n")
# A production endpoint omission, with the fixture hook left intact, is not the
# supplied PendingLeftOut mutant. This is a new constructed adversarial probe.
class ProductionPendingLeftOut(at.Base):
    def step(self):
        super().step()
        self.step_sums[-1] -= math.fsum(self.land.value(a.x) for a in self.agents if a.pending)
# Test the supplied instrument, then show numerical effect on already-used DEV seed 0.
probe=at.run_all(json.loads((p/"at_vectors.json").read_bytes()),ProductionPendingLeftOut)
hits=[v for v,failures in probe.items() if failures]
prod=ProductionPendingLeftOut(t,"A3").run()
print("NEW production pending omission AT hits",hits,"trace identical",prod.trace==good.trace,"actual f_bar delta",prod.f_bar()-good.f_bar())
import test_engine as te
print("NEW production pending omission broader scan alarms", sorted(te.scan(ProductionPendingLeftOut,1)))
