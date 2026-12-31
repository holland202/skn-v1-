"""DEV only. Extend ChatGPT PR 33 adapter. Supplied deliveries explicitly select AUTH_CTRL in fixture mode."""
import json,math,sys,inspect,hashlib,traceback
from pathlib import Path
from dataclasses import replace
import ref_v2
import skn_ref_pure as locked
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
        return dict(sums=means, states=state_obs, truths=truth_obs, decisions=decisions, sent=sent_obs,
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
          for i,x,f,tm,orig,stag,pending in v.get("agents_before",[])]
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
        arm=int(v["arm"][1])
        if v.get("kind")=="run":
            tape=replace(tape,initial=tuple(v["initial"]))
            sums={}
            def observe(frame,event,arg):
                if frame.f_code is ref.run.__code__ and event=="line" and frame.f_lineno==boundary:
                    d=frame.f_locals
                    sums[d["t"]]=math.fsum(ref.fitness(d["phi"],a.x) for a in d["agents"])
                return observe if frame.f_code is ref.run.__code__ else None
            boundary=inspect.getsourcelines(ref.run)[1]+next(i for i,line in enumerate(inspect.getsourcelines(ref.run)[0]) if line.strip()=="if t >= 21:")
            sys.settrace(observe)
            try: _,summary=ref.run(tape,arm)
            finally: sys.settrace(None)
        else:
            actual=run_fixture(tape,arm,fixture)
            sums={i+max(21,v["first_step"]):m*16 for i,m in enumerate(actual["sums"])}
        for e in v["expect"]:
            kind,expected=e["kind"],e["value"]
            where={k:w for k,w in e.items() if k not in ("kind","value")}
            if kind=="step_sum":got=sums[e["after"]].hex()
            elif kind=="f_bar":got=summary["mean_fitness"].hex()
            elif kind=="state":got=actual["states"][e["after"],e["slot"]]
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


for name,mod,path in [('X8',ref_v2,sys.argv[1]),('X9',locked,sys.argv[2])]:
    raw=Path(path).read_bytes()
    data=json.loads(raw)
    run=adapt(mod)
    with open(name+'_first.jsonl','x') as out:
        print(json.dumps(dict(input_sha=hashlib.sha256(raw).hexdigest(),engine_sha=hashlib.sha256(Path(mod.__file__).read_bytes()).hexdigest(),adapter_sha=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())),file=out,flush=True)
        for v in data['vectors']:
            row=dict(id=v['id'])
            try:
                checks=evaluate(mod,run,v,int(data['master']))
                row.update(checks=checks,passed=bool(checks) and all(c['passed'] for c in checks))
            except Exception:
                row.update(error=traceback.format_exc(),passed=False)
            print(json.dumps(row),file=out,flush=True)
            print(v['id'],row['passed'])
