"""Run from examples/diversity-005 with Python 3 and g++."""
from pathlib import Path
from hashlib import sha256
from statistics import mean, stdev
from tempfile import TemporaryDirectory
import subprocess
import csv

base = Path('../diversity-001')
src = (base/'sim.cpp').read_bytes()
table = (base/'table.txt').read_bytes()
assert sha256(src).hexdigest() == 'f5b3a147664893dc3c8771e035e5a7dc3b513e988721bb201c01f9cd3f89c66f'
assert sha256(table).hexdigest() == '1cef1b7560356c182a325859a50587c1f0a6d220c0cb75e823a39e6d3f4150eb'
core = src.decode().split('string batch(')[0]
def edit(old, new):
    global core
    assert core.count(old) == 1
    core = core.replace(old, new)

edit('struct Agent {',Path('regional.hpp').read_text()+'\nstruct Agent {\n    Memory memory;')
edit('double score=all.estimate(k);','double score=memory.score(z,k,fast);')
edit('int finds=0','int persistent=0, eligible=0; int finds=0')
edit('Agent a[A]; Result r;', 'Agent a[A]; Result r; hub=Shared{};')
edit('Eight move{},', '''hub.age();
        if(t)for(auto& x:a)++hub.peers[x.memory.previous];
        Eight move{},''')
edit('b.fast.age();','b.fast.age(); b.memory.age();')
edit('w.reward(z,shift && t>=80)','env5.reward(w,z,shift,t)')
edit('r.log(z,hit);','''b.memory.previous=k;
            if(first)b.memory.observe(z,k,hit,i,t);
            r.log(z,hit);''')
edit('if(t==19)', '''if(t==119 && a[0].memory.privateModel()){
            for(auto& x:a)for(int q=0;q<4;q++){
                auto& b=x.memory.belief[q];
                x.memory.earlier[q]=b.updates?b.top():-1;
            }
        }
        if(t==19)''')
edit('r.unique=int', '''if(a[0].memory.privateModel()){
        for(int q=0;q<4;q++)for(int i=0;i<A;i++)for(int j=0;j<i;j++){
            auto& x=a[i].memory; auto& y=a[j].memory;
            int u=x.earlier[q],v=y.earlier[q];
            if(u<0 || v<0)continue;
            r.eligible++;
            r.persistent+=u!=v && x.belief[q].top()==u && y.belief[q].top()==v;
        }
    }
    r.unique=int''')

driver = r'''
int main(){
    init();prepare();
    Belief b;
    assert(abs(b.estimate(0)-.23)<1e-12);
    b.add(2,1);assert(b.top()==2);
    b.age();assert(b.estimate(2)>.23);
    for(int s=72500000;s<72500512;s++){
        World w(s);env5.build(w);
        for(int g:{0,1})for(arm=0;arm<(g?7:12);arm++){
            U early=0, reset=0;
            for(int h=0;h<4;h++){
                if(arm>=7 && h!=2)continue;
                auto r=play(w,h,0,0,Hub,g,Mapper);
                if(h==0 && arm==0)cerr<<r.hash<<'\n';
                if(h==1)early=r.p20;
                if(h>1 && arm<7)assert(early==r.p20);
                if(h==2)reset=r.hash;
                assert(r.steps==1280 && r.persistent<=r.eligible && r.eligible<=112);
                cout<<s<<','<<h<<','<<g<<','<<arm<<','<<r.finds<<','<<r.post<<','<<r.unique
                    <<','<<r.persistent<<','<<r.eligible<<','<<hex<<r.hash<<dec<<'\n';
            }
            if(s==72500000)assert(play(w,2,0,0,Hub,g,Mapper).hash==reset);
        }
    }
}
'''
def run(code):
    with TemporaryDirectory() as d:
        Path(d,'test.cpp').write_text(code)
        Path(d,'table.txt').write_bytes(table)
        subprocess.run(['g++','-O2','-std=c++17','test.cpp'], cwd=d, check=True)
        return subprocess.run(['./a.out'], cwd=d, capture_output=True, check=True, text=True)


ref = src.decode().split('string batch(')[0].replace('double score=all.estimate(k);','double score=fast.estimate(k);')
reference = run(ref + '''
int main(){
    init();
    for(int s=72500000;s<72500512;s++){
        World w(s);
        for(int g:{0,1})cerr<<play(w,1,0,0,Hub,g,Mapper).hash<<'\\n';
    }
}''')
actual = run(core+driver)
assert actual.stderr == reference.stderr and len(actual.stderr.splitlines())==1024
rows = actual.stdout.splitlines()
assert len(rows)==31232
for i in range(4):
    with open(f'raw{i}.csv','w') as out:
        print('seed,world,gpt,arm,finds,second,unique,persistent,eligible,path',file=out)
        for row in rows[i*7808:(i+1)*7808]:
            print(row,file=out)
