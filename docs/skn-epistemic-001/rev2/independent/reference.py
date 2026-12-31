"""Plan-only trace implementation, 2026-12-31. No study endpoint computed."""
import math,struct,hashlib
from typing import NamedTuple

class State(NamedTuple):
    serial:int
    x:int
    f:float
    when:int
    stag:int=0
    look:tuple|None=None

def trace(tape,world,arm):
    p=dict(FAULTY=.03,CHANGING=0,BOTH=.12,RATE00=0,RATE01=.01,RATE06=.06,RATE12=.12)[world]
    assert arm in 'B HA HV HC HT RA RV RC RT SV'.split()
    theta=float.fromhex('0x1.b27247aff148fp-5')
    tables=list(tape.phi0)
    serial=16
    team=[]
    for k in range(200):
        t=k+1
        if world in ('CHANGING','BOTH'):
            for l,row in tape.shifts.get(t,()): tables[l]=row
        used=set()
        def read(x):
            assert i not in used
            used.add(i)
            if tape.u_glitch[k][i]<p: y=tape.u_unif[k][i]
            else:
                wrap=x|(x<<20)
                y=math.fsum(row[(wrap>>l)&127] for l,row in enumerate(tables))/20+.015*tape.z_gauss[k][i]
            return float(min(1.,max(0.,y)))
        def climb(s):
            x=s.x^(1<<tape.flips[k][i])
            y=read(x)
            return State(s.serial,x,y,t) if y>s.f else s._replace(stag=s.stag+1)
        victims=tape.victims.get(t,())
        new=[None]*16
        for i in sorted(victims):
            j=h='-'
            if arm=='B':
                x=tape.fallback[k][i]
                a=State(serial,x,read(x),t)
                word='BLANK'
            else:
                pool=sorted({(i+d)%16 for d in (-2,-1,1,2)}-set(victims))
                claim={u:struct.unpack('>f',struct.pack('>f',team[u].f))[0] for u in pool}
                if arm[0]=='R':
                    j=pool.pop(int(tape.pick1[k][i]*len(pool)))
                    h=pool[int(tape.pick2[k][i]*len(pool))]
                else:
                    j,h=sorted(pool,key=lambda u:(-claim[u],u))[:2]
                    if arm[0]=='S': j,h=h,j
                x=team[j].x
                if arm[1]=='A':
                    a=climb(State(serial,x,claim[j],team[j].when))
                    word='ADOPT'
                else:
                    a=State(serial,x,read(x),t)
                    word={'V':'VISIT','T':'TWO','C':'MATCH'}[arm[1]]
                    if arm[1]=='C' and abs(a.f-claim[j])>theta: word='MISMATCH'
                    if word in ('MISMATCH','TWO'):a=a._replace(look=(team[h].x,claim[h]))
            new[i]=a
            serial+=1
            yield f'R {t} {i} {word} {j} {h}\n'
        for i in range(16):
            if new[i] is not None:continue
            if k==0:
                x=tape.init[i]
                new[i]=State(i,x,read(x),t)
                continue
            a=team[i]
            if a.look:
                x,c=a.look
                y=read(x)
                word='CONFIRMED' if arm[1]=='C' and abs(y-c)<=theta else 'BETTER' if y>a.f else 'STAYED'
                new[i]=a._replace(look=None) if word=='STAYED' else State(a.serial,x,y,t)
                yield f'L {t} {i} {word}\n'
            elif a.stag==25:new[i]=State(a.serial,a.x,read(a.x),t)
            else:new[i]=climb(a)
        assert len(used)==16
        team=new
        for i,a in enumerate(team):
            look='-' if not a.look else f'{a.look[0]}:{a.look[1].hex()}'
            yield f'S {t} {i} {a.serial} {a.x} {a.f.hex()} {a.when} {a.stag} {look}\n'

if __name__=='__main__':
    import json,sys,fixtures2 as f,tapes2
    from pathlib import Path
    doc=json.loads(Path(sys.argv[1]).read_bytes())
    tapes={}
    with open('first.jsonl','x') as out:
        for name,want in doc['tapes'].items():
            kind,*args=name.split()
            tape={'toy':f.toy,'coarse':f.coarse,'border':lambda x:f.border(int(x)),'edge':lambda *a:f.edge(*map(float.fromhex,a)),'seed':lambda x:tapes2.make_tape(int(x))}[kind](*args)
            assert tape.digest()==want,name
            tapes[name]=tape
        for key,want in doc['runs'].items():
            name,w,a=key.split(' | ')
            got=hashlib.sha256(''.join(trace(tapes[name],w,a)).encode()).hexdigest()
            print(json.dumps([key,got,got==want]),file=out,flush=True)
