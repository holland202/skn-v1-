"""Constructed-only probes; no experiment seed, no mutation of sealed source."""
import dataclasses
import math
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/"engine"))
from fixtures import toy_tape
from skn_tapes import REV1
from skn_primary import Engine
from skn_score import interval, t_quantile

cfg=dataclasses.replace(REV1,horizon=80,epochs=tuple(range(20,80,10)))
tape=toy_tape("checkpoint-audit",cfg)
engine=Engine(tape,"A3",cfg)
while engine.t<20:engine.step()
state=engine.state_dict()
wrong_trace=Engine.resume({**state,"trace_sha":"0"*64},tape,cfg)
wrong_config=Engine.resume(state,tape,dataclasses.replace(cfg,p_glitch=0))
resume=Engine.resume(state,tape,cfg).run()
full=Engine(tape,"A3",cfg).run()
print("false trace hash accepted:",wrong_trace.t==engine.t)
print("changed sensor config accepted:",wrong_config.cfg.p_glitch==0)
print("resume suffix plus in-memory prefix equals full:",engine.trace+resume.trace==full.trace)
print("standalone resumed trace digest == full:",resume.trace_digest()==full.trace_digest())
print("standalone resumed query count",resume.queries(),"full",full.queries())
print("exact t",t_quantile(1199/1200,99))
for name,m in [("STAT01",.0164),("STAT04",.01645)]:
    c=.02*math.sqrt(.99)
    ci=interval([m+c]*50+[m-c]*50)
    print(name,ci)
