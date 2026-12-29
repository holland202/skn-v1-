"""Run from examples/diversity-006 with Python 3 and g++."""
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

prior = Path('../diversity-005')
header = (prior/'regional.hpp').read_bytes()
assert sha256(header).hexdigest()=='5bc38e6e3d8b17cb7fd4361fe72a60844e40a892e061a81a3f8cd81af8189feb'
schedule = header.decode().split('struct Schedule')[1].split('Rates hypotheses')[0]
edit('struct Agent {',Path('hub.hpp').read_text()+'\nusing Rates=array<double,4>;\nstruct Schedule'+schedule+'\nstruct Agent {')
edit('double score=all.estimate(k);','double score=memory6.score(z,k);')
edit('Agent a[A]; Result r;', 'Agent a[A]; Result r; memory6=HubMemory{};')
edit('Eight move{},','memory6.age(); Eight move{},')
edit('w.reward(z,shift && t>=80)','env5.reward(w,z,2,t)')
edit('fresh[i]=1;', 'fresh[i]=first;')
edit('if(loss && w.draw[t][i].link<.30){++r.lost;continue;}',
     '''if(w.draw[t][i].link<loss/100.){++r.lost;continue;}
                int cell=a[i].pos;
                memory6.accept(cell,w.kind[cell],hits[i]);''')
driver = r'''
int main(){
    init();
    for(int seed=72600000;seed<72600256;seed++){
        World w(seed);env5.build(w);
        auto run=[&](int loss){
            return play(w,0,loss,0,Hub,0,Mapper);
        };
        shape=0;X=Y=32;policy=1;
        auto ref=run(0);
        cerr<<ref.hash<<'\n';
        Rng r{mt19937_64(seed+4000000000ULL)};
        X=22+r.pick(21);Y=22+r.pick(21);
        for(shape=0;shape<2;shape++){
            U noSignal=0;
            for(int loss:{0,30,60,90,100})for(policy=0;policy<5;policy++){
                auto a=run(loss);
                assert(a.sent==a.unique && a.down==7*(a.sent-a.lost));
                if(!loss)assert(!a.lost);
                if(loss==100){
                    if(!policy)noSignal=a.hash;
                    assert(a.hash==noSignal && a.lost==a.sent);
                    continue;
                }
                int i=memory6.best;
                cout<<seed<<','<<shape<<','<<loss<<','<<"GFOLM"[policy]<<','
                    <<a.finds<<','<<a.unique<<','<<a.sent<<','<<a.lost<<','
                    <<X<<','<<Y<<','<<(policy==3?cut[i][0]:-1)<<','<<(policy==3?cut[i][1]:-1)
                    <<','<<hex<<a.hash<<dec<<'\n';
                if(seed==72600000)assert(run(loss).hash==a.hash);
            }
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


# Compile only the 005 simulator with a new aligned-boundary diagnostic driver.
old = (prior/'run.py').read_bytes()
assert sha256(old).hexdigest()=='3513a0290cb0342be4041212c7649a450354a622ed2bfb33fc8bb50b8843dbb5'
builder = old.decode().split('driver =')[0].replace("Path('regional.hpp')","Path('../diversity-005/regional.hpp')")
import sys
source = subprocess.check_output([sys.executable,'-c',builder+'\nprint(core)'],text=True)
check = run(source+r'''
int main(){
    init();prepare();arm=1;
    for(int s=72600000;s<72600256;s++){
        World w(s);env5.build(w);
        cerr<<play(w,2,0,0,Hub,0,Mapper).hash<<'\n';
    }
}''')
actual = run(core+driver)
assert actual.stderr==check.stderr and len(check.stderr.splitlines())==256
assert len(actual.stdout.splitlines())==10240
Path('raw.csv').write_text('seed,shape,loss,arm,finds,unique,sent,lost,x,y,xhat,yhat,path\n'+actual.stdout)
