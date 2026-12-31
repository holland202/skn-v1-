"""Cross-engine verification. DEV only. Frozen inputs/engines read-only.

Usage: python compare.py --sealed DIR --reference DIR --output DIR
Requires the exact sealed primary engine and the committed reference files, plus regenerated tapes and traces.
"""
import argparse
import csv
import dataclasses
import gzip
import hashlib
import json
import math
import statistics
import struct
import sys
from pathlib import Path

p = argparse.ArgumentParser()
p.add_argument("--sealed", type=Path, required=True)
p.add_argument("--reference", type=Path, required=True)
p.add_argument("--output", type=Path, required=True)
args = p.parse_args()
sealed, ref, output = (x.resolve() for x in (args.sealed,args.reference,args.output))
output.mkdir(parents=True, exist_ok=True)

# Validate inputs before importing either implementation.
def sha(data):
    return hashlib.sha256(data).hexdigest()


def check_manifest(path, root):
    n = 0
    for text in path.read_text().splitlines():
        h, name = text.split(maxsplit=1)
        assert sha((root / name).read_bytes()) == h, name
        n += 1
    return n


def verify_ledger(path):
    raw = path.read_bytes()
    assert raw.endswith(b"\n")
    rows = {}
    for line in raw.splitlines():
        h, body = line.split(b" ", 1)
        assert sha(body).encode() == h
        row = json.loads(body)
        k = row["seed"], row["arm"]
        assert k not in rows
        rows[k] = row
    assert set(rows) == {(s, f"A{a}") for s in range(20) for a in range(6)}
    return rows


assert check_manifest(sealed/"SHA256SUMS", sealed)==18
assert check_manifest(sealed/"engine/SHA256SUMS.pre-run", sealed/"engine")==8
assert sha((sealed/"PREDICTIONS_DUET.md").read_bytes())=="c785f64c2e5817fb0bb909004bc0e78b5f3f811aac5c0d69480dc4a8acc322a4"
assert sha((ref/"skn_ref_pure.py").read_bytes())=="84162b404361bcde75a9bab6f78d9fd8f3eb6fefe0c2a23afd4a0529feccc6ae"
assert sha((ref/"TRACE_SHA256.txt").read_bytes())=="bdf1f3706482e4dff616aed835640e895e726d41b962e32166b94e37c1b2a770"
assert sha((ref/"RESULTS.csv").read_bytes())=="0176b81dfc3b3e80f27acb9a68523e70e78e298ebac73a55ec979108aa082a32"

sys.path[:0] = [str(sealed/"engine"), str(ref)]
from skn_primary import Engine, ARMS
from skn_tapes import make_tape, REV1
from skn_ref_pure import parse_tape, run, fitness, neighbors
import numpy as np

ledgers = {"rev1":verify_ledger(sealed/"results/dev.jsonl"),
           "noglitch":verify_ledger(sealed/"results/dev_noglitch.jsonl")}
tape_hashes = {name:digest for digest,name in map(str.split,(ref/"TAPE_SHA256.txt").read_text().splitlines())}
trace_hashes = {name:digest for digest,name in map(str.split,(ref/"TRACE_SHA256.txt").read_text().splitlines())}
locked = {(int(r["seed"]),f"A{r['arm']}"):r for r in csv.DictReader((ref/"RESULTS.csv").open())}
assert len(locked)==120
records = []
diagnostics = []

def diag_from_trace(trace, tape):
    """Independent posthoc audit of sender selection; uses only recorded state and tape."""
    old, current = {}, {}
    inst_slot = {}
    by_t = {}
    for ln in trace.decode("ascii").splitlines():
        p = ln.split()
        by_t.setdefault(int(p[1]), []).append(p)
    phi = dict(tape.phi)
    records = []
    for t, lines in sorted(by_t.items()):
        phi.update(tape.shifts.get(t, {}))
        victims = set(tape.victims.get(t, ()))
        current = {}
        for p in lines:
            if p[0]=="S":
                slot, inst, x = map(int,p[2:5])
                current[slot] = (inst,x,None if p[5]=="-" else float.fromhex(p[5]),
                                 None if p[6]=="-" else int(p[6]),None if p[7]=="-" else int(p[7]),
                                 bool(int(p[9])))
                inst_slot[inst]=slot
            else:
                slot, decision, sender, count = int(p[2]),p[3],p[4],int(p[5])
                offers=[]
                for j in sorted(neighbors(slot)-victims):
                    _,x,v,tm,origin,pending=old[j]
                    if pending:continue
                    val=struct.unpack(">f", struct.pack(">f",v))[0]
                    true=fitness(phi,x)
                    offers.append((j,val,true,tm,origin))
                if decision=="BLANK":continue
                assert len(offers)==count
                chosen=next((o for o in offers if str(o[0])==sender),None)
                if chosen is None:continue
                _,val,true,tm,origin=chosen
                records.append(dict(decision=decision, any_accurate=any(abs(v-f)<=.04 for _,v,f,_,_ in offers),
                 chosen_accurate=abs(val-true)<=.04, chosen_glitched=tape.glitch[tm][inst_slot[origin]]<.12,
                 chosen_error=val-true, chosen_true=true, best_true=max(o[2] for o in offers)))
        old=current
    return records

for seed in range(20):
    name=f"dev-seed-{seed:02}"
    raw=gzip.decompress((ref/"tapes"/(name+".txt.gz")).read_bytes())
    digest=sha(raw)
    assert digest==tape_hashes[name]
    rt=parse_tape(raw)
    pt=make_tape(seed)
    assert pt.digest()==digest
    for condition in ("rev1","noglitch"):
        cfg=REV1 if condition=="rev1" else dataclasses.replace(REV1,p_glitch=0)
        # No changes to reference engine or original tape; every derived glitch value prevents a glitch.
        rinput=rt if condition=="rev1" else dataclasses.replace(rt,glitch={t:(0.5,)*16 for t in range(1,201)})
        for arm in ARMS:
            a=int(arm[1])
            saved=ledgers[condition][seed,arm]
            assert saved["tape"]==digest
            wire=hashlib.sha256()
            def tap(t,receiver,frames):
                for frame in frames:
                    sender=frame[13]
                    wire.update(struct.pack(">HBB",t,sender,receiver)+frame)
                return frames
            e=Engine(pt,arm,cfg,channel=tap).run()
            pbytes=("\n".join(e.trace)+"\n").encode("ascii")
            assert e.trace_digest()==sha(pbytes)
            rbytes,rs=run(rinput,a)
            if condition=="rev1":
                fn=f"{name}-{arm}.txt"
                assert sha(rbytes)==trace_hashes[fn]==locked[seed,arm]["trace_sha256"]
                assert rbytes==(ref/"results"/fn).read_bytes()
                assert rs["frame_sha256"]==locked[seed,arm]["frame_sha256"]
            first=""
            if pbytes!=rbytes:
                from itertools import zip_longest
                first=next(f"line {i}: primary={x!r} reference={y!r}" for i,(x,y) in enumerate(zip_longest(pbytes.splitlines(),rbytes.splitlines()),1) if x!=y)
            checks=e.queries()==rs["queries"]==3200 and set(e.sensor.calls.values())=={1} and set(e.sensor.calls)=={(t,i) for t in range(1,201) for i in range(16)}
            records.append(dict(condition=condition,seed=seed,arm=arm,tape_sha256=digest,
                 ledger_trace_sha256=saved["trace"],primary_trace_sha256=sha(pbytes),reference_trace_sha256=sha(rbytes),
                 lines=len(e.trace),first_divergence=first,ledger_trace_match=saved["trace"]==sha(pbytes),
                 trace_bytes_match=pbytes==rbytes,ledger_fitness_match=saved["f_bar"]==e.f_bar(),
                 fitness_exact=e.f_bar()==rs["mean_fitness"],primary_fitness=e.f_bar(),reference_fitness=rs["mean_fitness"],
                 primary_queries=e.queries(),reference_queries=rs["queries"],query_cells_match=checks,
                 tx_bytes=e.tx_bytes,rx_bytes=e.rx_bytes,wire_actual_match=wire.hexdigest()==rs["frame_sha256"],
                 bytes_match=e.tx_bytes==e.rx_bytes==saved["tx"]==rs["tx_bytes"]==rs["rx_bytes"],
                 A3_quadrants_match=(rs["quadrants"]==saved["quadrants"]) if arm=="A3" else "",
                 refusals_match=(rs["refuses"]==saved["decisions"].get("REFUSE_RESIDUAL",0)) if arm in ("A3","A4") else ""))
            if condition=="rev1" and arm=="A3":
                rows=diag_from_trace(rbytes,rt)
                assert len(rows)==saved["chosen"]
                assert sum(d["chosen_glitched"] for d in rows)==saved["chosen_glitched"]
                assert [d["chosen_error"] for d in rows]==saved["chosen_error"]
                assert [d["chosen_true"] for d in rows]==saved["chosen_true"]
                diagnostics.extend(rows)
    print("paired seed", seed, flush=True)

with (output/"CROSS_ENGINE.csv").open("w",newline="") as f:
    w=csv.DictWriter(f,fieldnames=list(records[0]));w.writeheader();w.writerows(records)
summ={}
for condition in ("rev1","noglitch"):
    r=[v for v in records if v["condition"]==condition]
    summ[condition]={k:sum(x[k] is True for x in r) for k in ("ledger_trace_match","trace_bytes_match","ledger_fitness_match","fitness_exact","query_cells_match","wire_actual_match","bytes_match")}
    summ[condition]["A3_quadrants_match"]=sum(x["A3_quadrants_match"] is True for x in r)
    summ[condition]["refusals_match_A3_A4"]=sum(x["refusals_match"] is True for x in r)
    summ[condition]["trace_lines"]=sum(x["lines"] for x in r)
    summ[condition]["max_fitness_diff"]=max(abs(x["primary_fitness"]-x["reference_fitness"]) for x in r)
    rr=ledgers[condition]
    summ[condition]["means"]={a:statistics.mean(x["reference_fitness"] for x in r if x["arm"]==a) for a in ARMS}
    summ[condition]["A3_refused"]=sum(x["decisions"].get("REFUSE_RESIDUAL",0) for k,x in rr.items() if k[1]=="A3")
    print(condition,summ[condition])
d=diagnostics
summ["A3_posthoc_independent"]={k:sum(x[k] for x in d) for k in ("any_accurate","chosen_accurate","chosen_glitched")}
summ["A3_posthoc_independent"].update(n=len(d),mean_chosen_error=statistics.mean(x["chosen_error"] for x in d),
     mean_chosen_true=statistics.mean(x["chosen_true"] for x in d),mean_best_true=statistics.mean(x["best_true"] for x in d),
     refused_below_random=sum(x["decision"]=="REFUSE_RESIDUAL" and x["chosen_true"]<.5 for x in d),
     mean_refused_truth=statistics.mean(x["chosen_true"] for x in d if x["decision"]=="REFUSE_RESIDUAL"))
summ["numpy"]=np.__version__
(output/"COMPARISON_SUMMARY.json").write_text(json.dumps(summ,indent=2)+"\n")
print("independent posthoc:",summ["A3_posthoc_independent"])
