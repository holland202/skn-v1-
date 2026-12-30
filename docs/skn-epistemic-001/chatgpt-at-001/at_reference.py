"""DEV_ONLY acceptance adapter for locked ChatGPT reference.

No alteration to locked source or its forecast. The fixture entry point is mechanically
derived from verified source, adding setup/channel/observations, not policy changes.
The original reference has no mid-episode injection or AUTH-CTRL channel API.
"""
import argparse
import gzip
import hashlib
import inspect
import json
from pathlib import Path
import sys
from collections import Counter

REF_HASH="84162b404361bcde75a9bab6f78d9fd8f3eb6fefe0c2a23afd4a0529feccc6ae"
TRACE_HASH="bdf1f3706482e4dff616aed835640e895e726d41b962e32166b94e37c1b2a770"
VECTOR_HASH="0bae18f4e10b2024ae112bb3cc66018f1ecc9170bc54de51418a1dc9ac1361e6"

def sha(b): return hashlib.sha256(b).hexdigest()

def load_locked(reference):
    source=reference/"skn_ref_pure.py"
    if sha(source.read_bytes())!=REF_HASH:
        raise ValueError("locked reference changed")
    if sha((reference/"TRACE_SHA256.txt").read_bytes())!=TRACE_HASH:
        raise ValueError("locked trace manifest changed")
    sys.path.insert(0,str(reference))
    import skn_ref_pure as ref
    if Path(ref.__file__).resolve()!=source.resolve():
        raise ValueError("wrong import")
    return ref

def adapt(ref):
    src=inspect.getsource(ref.run)
    def patch(old,new):
        nonlocal src
        if src.count(old)!=1: raise ValueError("anchor mismatch")
        src=src.replace(old,new,1)
    patch("def run(tape, arm):", "def run_fixture(tape, arm, fixture=None):")
    patch("    next_instance = M\n","""    next_instance = M if fixture is None else fixture["next_instance"]
    state_obs, truth_obs, sent_obs, dropped_obs = {}, {}, {}, {}
    first = 1 if fixture is None else fixture["first_step"]
    last = T if fixture is None else fixture["last_step"]
""")
    patch("""    agents = tuple(fresh(i, x, 1, i) for i, x in enumerate(tape.initial))
    for t in range(1, T + 1):""","""    agents = tuple(fresh(i, x, 1, i) for i, x in enumerate(tape.initial)) if fixture is None else tuple(fixture["initial"])
    for t in range(first, last + 1):""")
    patch("""                    for sender in sorted(neighbors(i).difference(victims)):
                        if old[sender].pending:
                            continue
                        frame = encode(old[sender], t, sender, key)
                        tx += len(frame)
                        rx += len(frame)
                        frames.update(struct.pack(">HBB", t, sender, i) + frame)
                        packet, status = decode(frame, t, i, key, seen)
                        if status != "VALID":
                            raise AssertionError(f"intact frame rejected: {status}")
                        packets.append(packet)""","""                    outgoing = []
                    for sender in sorted(neighbors(i).difference(victims)):
                        if old[sender].pending:
                            continue
                        frame = encode(old[sender], t, sender, key)
                        tx += len(frame)
                        outgoing.append(frame)
                    sent_obs[t, i] = tuple(outgoing)
                    arrivals = outgoing
                    if fixture is not None:
                        arrivals = fixture["delivered"].get((t, i), outgoing)
                        if fixture["reverse_delivery"] and (t, i) not in fixture["delivered"]:
                            arrivals = list(reversed(arrivals))
                    for frame in arrivals:
                        rx += len(frame)
                        # Record only known-length valid-or-invalid wire frames for diagnostics.
                        if len(frame) >= 14:
                            frames.update(struct.pack(">HBB", t, frame[13], i) + frame)
                        packet, status = decode(frame, t, i, key, seen)
                        if status != "VALID":
                            if fixture is None:
                                raise AssertionError(f"intact frame rejected: {status}")
                            # Explicit AUTH-CTRL transport injection; no renaming or
                            # changing locked decoder's refusal reasons.
                            if (t, i) not in fixture["delivered"]:
                                raise AssertionError(f"intact frame rejected: {status}")
                            dropped_obs[status] = dropped_obs.get(status, 0) + 1
                            continue
                        packets.append(packet)""")
    patch("""        if t >= 21:
            means.append""","""        if fixture is not None:
            for i, a in enumerate(agents):
                state_obs[t, i] = [a.instance, a.x, None if a.value is None else a.value.hex(),
                                  a.measured, a.measurer, a.stagnation, int(a.pending)]
                truth_obs[t, i] = fitness(phi, a.x).hex()
        if t >= 21:
            means.append""")
    patch("    if queries != {(t, i) for t in range(1, T + 1) for i in range(M)}:",
          "    if queries != {(t, i) for t in range(first, last + 1) for i in range(M)}:")
    patch("    assert len(lines) == 3236 and len(means) == 180 and next_instance == 52",
          """    if fixture is not None:
        decisions = {}
        for line in lines:
            tokens = line.split()
            if tokens[0] == "R":
                decisions[int(tokens[1]), int(tokens[2])] = [tokens[3], None if tokens[4] == "-" else int(tokens[4]), int(tokens[5])]
        return dict(states=state_obs, truths=truth_obs, decisions=decisions, sent=sent_obs,
                    bytes=[tx, rx], dropped=dropped_obs, rx=rx, queries=len(queries))
    assert len(lines) == 3236 and len(means) == 180 and next_instance == 52""")
    ns=dict(vars(ref))
    exec(compile(src,"<locked-reference-fixture-adapter>","exec"),ns)
    return ns["run_fixture"]

def tables(spec, loci=range(20)):
    d={l:[float.fromhex(spec["default"])]*128 for l in loci}
    for l,idx,val in spec["set"]:
        d[l][idx]=float.fromhex(val)
    return {l:tuple(row) for l,row in d.items()}

def fixture_input(ref, v, master):
    cells={int(t):row for t,row in v["cells"].items()}
    def column(k,f): return {t:tuple(f(a) for a in row[k]) for t,row in cells.items()}
    tape=ref.Tape("fixture "+v["id"],master,tables(v["landscape"]),
                  {int(t):tables(s,s["loci"]) for t,s in v["shifts"].items()},
                  column("u_glitch",float.fromhex),column("z_gauss",float.fromhex),column("u_unif",float.fromhex),
                  {int(t):tuple(slots) for t,slots in v["victims"].items()},column("fallback",int),column("flips",int),())
    init=[ref.Agent(i,x,None if f is None else float.fromhex(f),tm,orig,stag,bool(pending))
          for i,x,f,tm,orig,stag,pending in v["agents_before"]]
    fixture={k:v[k] for k in ("next_instance","first_step","last_step","reverse_delivery")}
    fixture.update(initial=init,delivered={tuple(map(int,key.split(":"))):[bytes.fromhex(f) for f in frames]
                                       for key,frames in v["delivered"].items()})
    return tape,fixture

def evaluate(ref,run_fixture,v,master):
    checks=[]
    def record(kind,expected,got,identity=None):
        checks.append(dict(kind=kind,where=identity,expected=expected,actual=got,passed=expected==got))
    if v.get("kind")=="landscape":
        phi=tables(v["landscape"])
        if v["shift"] is not None: phi.update(tables(v["shift"],v["shift"]["loci"]))
        for state,expected in v["expect"]:
            record("fitness",expected,ref.fitness(phi,state).hex(),state)
    elif v.get("kind")=="frame":
        x,value,measured,step,origin,sender=v["fields"]
        key=ref.key_for(int(v["master"]))
        if key.hex()!=v["key"]: raise ValueError("fixture key conflicts with R8")
        frame=ref.encode(ref.Agent(origin,x,float.fromhex(value),measured,origin),step,sender,key)
        record("frame",v["expect"],frame.hex())
    else:
        tape,fixture=fixture_input(ref,v,master)
        actual=run_fixture(tape,int(v["arm"][1]),fixture)
        for e in v["expect"]:
            kind,expected=e["kind"],e["value"]
            where={k:w for k,w in e.items() if k not in ("kind","value")}
            if kind=="state":got=actual["states"][e["after"],e["slot"]]
            elif kind=="truth":got=actual["truths"][e["after"],e["slot"]]
            elif kind=="decision":got=actual["decisions"].get((e["step"],e["slot"]))
            elif kind in ("bytes","rx","dropped"):got=actual[kind]
            elif kind=="sent":
                sender=bytes.fromhex(expected)[13]
                matches=[f.hex() for f in actual["sent"].get((e["step"],e["receiver"]),()) if f[13]==sender]
                got=matches[0] if len(matches)==1 else matches
            else:raise ValueError("unknown assertion "+kind)
            record(kind,expected,got,where)
    return checks

def regression(ref,run_fixture,reference):
    manifest={name:dig for dig,name in map(str.split,(reference/"TRACE_SHA256.txt").read_text().splitlines())}
    tape_manifest={name:dig for dig,name in map(str.split,(reference/"TAPE_SHA256.txt").read_text().splitlines())}
    for seed in range(20):
        name=f"dev-seed-{seed:02}"
        raw=gzip.decompress((reference/"tapes"/(name+".txt.gz")).read_bytes())
        if sha(raw)!=tape_manifest[name]:raise ValueError("bad tape")
        tape=ref.parse_tape(raw)
        for arm in range(6):
            trace,summary=run_fixture(tape,arm)
            locked_trace=(reference/"results"/f"{name}-A{arm}.txt").read_bytes()
            # Verify both byte equality and manifest identity, plus exact original summaries.
            original_trace,original_summary=ref.run(tape,arm)
            assert trace==original_trace==locked_trace
            assert sha(trace)==manifest[f"{name}-A{arm}.txt"]
            assert summary==original_summary
    return 120

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--reference",type=Path,required=True)
    p.add_argument("--vectors",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    p.add_argument("--regression-only",action="store_true")
    a=p.parse_args()
    ref=load_locked(a.reference.resolve())
    test_run=adapt(ref)
    n=regression(ref,test_run,a.reference)
    print(f"adapter ordinary-mode regression {n}/120 exact trace and summary matches",flush=True)
    if a.regression_only:return
    raw=a.vectors.read_bytes()
    if sha(raw)!=VECTOR_HASH:raise ValueError("wrong acceptance vectors")
    data=json.loads(raw)
    if data["theta_res"]!=ref.THETA.hex():raise ValueError("theta pin mismatch")
    results=[]
    for v in data["vectors"]:
        try:
            checks=evaluate(ref,test_run,v,int(data["master"]))
            results.append(dict(id=v["id"],method="locked primitive" if v.get("kind") in ("landscape","frame") else "fixture-adapted reference",
                                status="PASS" if all(x["passed"] for x in checks) else "FAIL",checks=checks))
        except Exception as e:
            results.append(dict(id=v["id"],status="ERROR",error=repr(e),checks=[]))
    result={"reference_sha256":REF_HASH,"vector_sha256":VECTOR_HASH,"regression":n,"results":results}
    # Never replace a first result.
    with a.output.open("x") as f:json.dump(result,f,indent=2);f.write("\n")
    for r in results:print(r["id"],r["status"],sum(x["passed"] for x in r["checks"]),"/",len(r["checks"]),r.get("error",""))
    print("vector totals",dict(Counter(r["status"] for r in results)))
    print("assertion totals",dict(Counter(x["passed"] for r in results for x in r["checks"])))
    return 0 if all(r["status"]=="PASS" for r in results) else 1

if __name__=="__main__":sys.exit(main())
