"""Constructed controls only. No simulation driver, study seeds or network."""
from collections import Counter
from itertools import product
from statistics import mean, stdev, pstdev, correlation
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter_ns
import sys, json, struct, random, math, hashlib, hmac
import scipy
from scipy.stats import t, norm, binom

start = perf_counter_ns()
def record(name, **kw):
    global start
    now = perf_counter_ns()
    print(json.dumps(dict(case=name, ns_since_previous=now-start, **kw),
                     allow_nan=False, sort_keys=True))
    start = now

def check(condition):
    if not condition:
        raise AssertionError("unexpected fixture output")

record("runtime", python=sys.version.split()[0], scipy=scipy.__version__)
def verdict(lo, hi, margin=.010, sign=1):
    if sign < 0:
        lo, hi, margin = -hi, -lo, -margin
    return "SUP" if lo > margin else "REF" if hi < margin else "INS"

def interval(x, k=6, se=None, sign=1, margin=.010):
    m = mean(x)
    width = float(t.ppf(1-.01/(2*k),99))*(stdev(x)/10 if se is None else se)
    return [m, m-width, m+width, verdict(m-width,m+width,margin,sign)]

def sym(m,s=.02):
    c = s*math.sqrt(.99)
    return [m+c*(-1)**i for i in range(100)]

def bca_two(x, remove=False):
    # For two support points the count at the larger point is binomial.
    n = len(x)
    lo, hi = sorted(set(x))
    r = x.count(hi)
    z0 = norm.ppf(binom.cdf(r-1,n,r/n)+.5*binom.pmf(r,n,r/n))
    centered = [v-mean(x) for v in x]
    acc = sum(v**3 for v in centered)/(6*sum(v*v for v in centered)**1.5)
    if remove:
        acc = 0
    ends = []
    for q in (.01/12,1-.01/12):
        z = norm.ppf(q)+z0
        adjusted = norm.cdf(z0+z/(1-acc*z))
        ends.append(float(lo+(hi-lo)*binom.ppf(adjusted,n,r/n)/n))
    return [float(acc),float(z0),*ends,verdict(*ends)]

record("critical", t6=float(t.ppf(1-.01/12,99)))
for label,m in [("STAT-01",.01640),("STAT-04",.01645)]:
    x = sym(m)
    good = interval(x)
    bad = interval(x,k=5) if m==.0164 else interval(x,se=pstdev(x)/10)
    check([good[-1],bad[-1]]==["INS","SUP"])
    record(label,intact=good,mutant=bad)

# Four blocks chosen so reversal gives zero covariance with the original.
u = [.5+.1*math.sqrt(1.98)*v for v in [1,-1,0,0] for _ in range(25)]
d = sym(.02,.01)
a = [v+w for v,w in zip(u,d)]
rev = list(enumerate(u))[::-1]
good = interval([v-dict(rev)[i] for i,v in enumerate(a)])
for label,bad in [("STAT-02",interval(d,se=math.hypot(stdev(a),stdev(u))/10)),
                  ("STAT-03",interval([v-w for v,(_,w) in zip(a,rev)]))]:
    check([good[-1],bad[-1]]==["SUP","INS"])
    record(label,intact=good,mutant=bad)
pal = [.5+.1*math.sqrt(.99)*v for v in [1,-1,-1,1] for _ in range(25)]
check(pal==pal[::-1])
record("STAT-03-counterexample",sd=stdev(pal),reversal_changes_nothing=True)

for label,x in [("STAT-05",[.015]*95+[-.025]*5),("BEN2-05-SUP",sym(.03)),
                ("BEN2-05-INS",sym(.01))]:
    main = interval(x)
    b = bca_two(x)
    b0 = bca_two(x,True)
    flag = main[-1]!=b[-1]
    check(flag == (label=="STAT-05"))
    record(label,sd=stdev(x),authoritative=main,bca=b,without_acceleration=b0,
           discordant=flag,suppress_flag_detected=flag,
           acceleration_mutant_detected_by_flag=(b0[-1]!=b[-1]))

def f32(x):
    return struct.unpack(">f",struct.pack(">f",x))[0]

def compound(A,B):
    # CMP-01: proxy wraps evaluator below reporting, including direct calls.
    calls = Counter()
    reported = 0
    def query(slot, step, direct=False):
        nonlocal reported
        calls[slot,step] += 1
        reported += int(not direct)
        return .75
    for step in range(1,31):
        for slot in range(16):
            if (slot,step)==(0,20):
                allow = abs(query(slot,step,A)-.75) <= .053
                if B and allow:
                    query(slot,step)
            else:
                query(slot,step)
    q = [reported,sum(calls.values()),max(calls.values())]
    # CMP-02: synthetic frame format/key, no claim of protocol compatibility.
    key = b"fixture only"
    tap, entries = Counter(), Counter()
    valid = dropped = rx = 0
    for recv in (0,1):
        senders = sorted({(recv+i)%16 for i in (-2,-1,1,2)}-{0,1})
        for j,sender in enumerate(senders):
            payload = struct.pack(">IfHHBB",1,.75,19,1,sender,recv)
            tag = hmac.digest(key,payload,"sha256")
            frame = payload+tag
            if j==0:
                frame = frame[:-1]+bytes([frame[-1]^1])
            event = (20,sender,recv,hashlib.sha256(frame).hexdigest())
            tap[event] += 1
            ok = hmac.compare_digest(frame[-32:],hmac.digest(key,frame[:-32],"sha256"))
            if ok or not B:
                entries[event] += 1
                rx += len(frame)
                valid += len(frame)*ok
                dropped += len(frame)*(not ok)
        if A:
            rx += (4-len(senders))*46
    wire = [rx,valid,dropped,entries==tap]
    # CMP-03: compare signed numeric outputs, not just category.
    vectors = [sym(v) for v in (.030,.002,.010)]
    expected = [interval(x) for x in vectors]
    got = [interval([-v for v in x] if A else x,sign=-1 if B else 1,
                    margin=-.01 if B else .01) for x in vectors]
    flags = [reported==480,rx==276,[r[-1] for r in got]==[r[-1] for r in expected]]
    check(flags==[A==B]*3)
    check((sum(calls.values())==480 and max(calls.values())==1)==(not B))
    check((wire[1:]==[184,92,True])==(not B))
    check((got==expected)==(not A and not B))
    record("CMP-01/02/03",A=A,B=B,queries=q,wire=wire,numeric=got,naive_pass=flags)
    # CMP-04: isolated shift and verifier component checks only.
    rng = random.Random(3)
    tables = [[rng.random() for _ in range(128)] for _ in range(20)]
    deltas = []
    for step in [20,35,50,65,80]:
        for locus in rng.sample(range(20),6):
            new = [rng.random() for _ in range(128)]
            old = tables[locus]
            if not B:
                tables[locus]=new
            deltas.append(mean(abs(x-y) for x,y in zip(old,tables[locus])))
    accepted = A or abs(.9-.2)<=.053
    check(accepted==A and (min(deltas)==0)==B)
    record("CMP-04-components",A=A,B=B,wrong_allow=accepted,min_delta=min(deltas),
           unchanged=deltas.count(0),episode_masking="untested")
for A,B in product((False,True),repeat=2):
    compound(A,B)

theta = 2.5*math.sqrt(2)*.015
for label,y in [("given",f32(.7)+theta),("interior",(.7+f32(.7))/2+theta)]:
    result = [abs(y-v)<=theta for v in (f32(.7),.7)]
    record("DIFF-02A-"+label,wire=f32(.7),measurement=y,allow_wire_then_raw=result)
    if label=="interior":
        check(result==[False,True])

for ids in [(15,2),(2,15)]:
    best = min(ids,key=lambda i:(-f32(.75),i))
    check(best==2)
    record("LOSS-03/DIFF-02B",order=ids,chosen=best,arrival=ids[0],max_id=max(ids))
wrong = lambda i: {(i+d)%16 for d in (-2,-1,1,3)}
check(all(wrong(i+5)=={(j+5)%16 for j in wrong(i)} for i in range(16)))
record("META-01",wrong_stencil_rotation_preserved=True)
# Wrong wrapping still extracts seven complemented bits.
def index(x,i):
    return sum(((x>>((i+j)%19))&1)<<j for j in range(7))
check(all(index(0x54321,i)^index(0x54321^0xfffff,i)==127 for i in range(20)))
record("META-02",wrong_wrap_complement_preserved=True)

rng = random.Random(7007)
truth = [.25+.5*rng.random() for _ in range(200)]
e = [rng.gauss(0,.015) for _ in truth]
z = [rng.gauss(0,.015) for _ in truth]
for rho in [0,.5,.9]:
    s = [f32(v+u) for v,u in zip(truth,e)]
    r = [v+rho*u+math.sqrt(1-rho**2)*w for v,u,w in zip(truth,e,z)]
    def fisher(a,b):
        return math.atanh(correlation(a,b))*math.sqrt(197)
    stat = fisher([x-v for x,v in zip(s,truth)],[x-v for x,v in zip(r,truth)])
    record("CORR-01/03",rho=rho,error_z=stat,raw_z=fisher(s,r),
           flagged=abs(stat)>3.2905)
    check((abs(stat)>3.2905)==(rho!=0))

with TemporaryDirectory() as folder:
    p = Path(folder)/"test.jsonl"
    clean = b''.join(json.dumps(dict(i=i)).encode()+b'\n' for i in range(3))
    for torn in [False,True]:
        original = clean+(b'{"x":"'+b'x'*21 if torn else b'')
        p.write_bytes(original)
        def load(ignore):
            for line in p.read_bytes().splitlines():
                try:
                    json.loads(line)
                except json.JSONDecodeError:
                    if not ignore:
                        return "LEDGER_CORRUPT_TAIL"
            return "LEDGER_OK"
        check(p.read_bytes()==original and (load(False)!=load(True))==torn)
        record("INT-03",extra=len(original)-len(clean),intact=load(False),mutant=load(True))

# Post-inspection regression checks. This is an exact distribution fixture,
# not a tolerance for a Monte Carlo realization.
x = [.015]*95+[-.025]*5
def numeric_ok(v):
    return all(abs(a-b)<1e-12 for a,b in zip(v[:4],
        [-.06882472016116851,-.0651939584472179,.0086,.0146]))
check(numeric_ok(bca_two(x)) and not numeric_ok(bca_two(x,True)))
record("post-STAT-05",numeric_intact=True,numeric_mutant=False)

# A test of >= against > at an exactly representable threshold is separate.
for v in (.7,.6):
    y = f32(v)+theta
    record("post-boundary",source=v,residual_minus_threshold=abs(y-f32(v))-theta,
           wire=abs(y-f32(v))<=theta,raw=abs(y-v)<=theta)

def ring_oracle(i):
    return {j for j in range(16) if min(abs(i-j),16-abs(i-j)) in (1,2)}
check(all(wrong(i)!=ring_oracle(i) for i in range(16)))
check(any(index(1<<19,i)!=int((format(1<<19,"020b")[::-1]*2)[i:i+7][::-1],2)
          for i in range(20)))
record("post-geometry",wrong_stencil_detected=True,wrong_wrap_detected=True)
