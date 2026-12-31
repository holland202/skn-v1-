"""Run from examples/diversity-003 with Python 3 and g++."""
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
arms = 'mapper adaptive fast personal sham pooled'.split()

def edit(old, new):
    global core
    assert core.count(old) == 1
    core = core.replace(old, new)

edit('struct Agent {', '''int arm;
struct Agent {
    double evidence=0;
    bool recent() const { return arm==2 || (arm>=3 && evidence>0); }''')
edit('double score=all.estimate(k);',
     'double score=recent()?fast.estimate(k):all.estimate(k);')
edit('novel[r]*', '(arm==1?1.:novel[r])*')
edit('int finds=0', 'int mixed=0; int finds=0')
edit('bitset<A> roles;', 'bitset<A> roles; int recentCount=0;')
edit('b.fast.age();', '''b.fast.age();
            b.evidence*=.94;
            recentCount+=b.recent();''')
edit('if(!t)r.initial', '''r.mixed+=(recentCount>0 && recentCount<A);
        if(!t)r.initial''')
edit('r.log(z,hit);', '''if(first && arm>=3){
                double f=b.all.estimate(k)-hit, q=b.fast.estimate(k)-hit;
                b.evidence+=(arm==4?-1:1)*(f*f-q*q);
            }
            r.log(z,hit);''')
edit('if(net==Silent)continue;', '''if(arm==5){
            double total=0;
            for(auto& x:a)total+=x.evidence;
            for(auto& x:a)x.evidence=total/A;
        }
        if(net==Silent)continue;''')

driver = r'''
int main(){
    init();
    for(int s=72300000;s<72300256;s++){
        World w(s);
        for(int g:{0,1})for(arm=0;arm<6;arm++){
            auto run=[&](int shift){
                return play(w,shift,0,0,Hub,g,arm==1?Adaptive:Mapper);
            };
            auto stable=run(0), shifted=run(1);
            assert(stable.p80==shifted.p80);
            if(s==72300000)assert(run(0).hash==stable.hash);
            for(auto& r:{stable,shifted}){
                if(arm!=3 && arm!=4)assert(!r.mixed);
                cout<<s<<','<<g<<','<<arm<<','<<r.finds<<','<<r.post<<','<<r.unique<<','<<r.mixed<<'\n';
                if(arm<2)cerr<<r.hash<<'\n';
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

# Compile original reference separately, varying only adaptive novelty.
ref = src.decode().split('string batch(')[0].replace('struct Agent {','int arm; struct Agent {')
ref = ref.replace('novel[r]*','(arm==1?1.:novel[r])*')
reference = run(ref + driver.replace('arm<6','arm<2').replace('r.mixed','0'))
actual = run(core + driver)
assert reference.stderr == actual.stderr and len(actual.stderr.splitlines()) == 2048
data = {}
with open('raw.csv','w',newline='') as out:
    writer = csv.writer(out,lineterminator='\n')
    writer.writerow(['seed','gpt','arm','shift','finds','post','unique','mixed'])
    for i,line in enumerate(actual.stdout.splitlines()):
        seed,g,a,*metrics = map(int,line.split(','))
        key = seed,g,a,i%2
        assert key not in data
        data[key] = metrics
        writer.writerow([*key,*metrics])
assert len(data)==6144
seeds = range(72300000,72300256)
print('shift gpt arm finds post unique mixed_fraction')
for h in (0,1):
    for g in (0,1):
        for a,name in enumerate(arms):
            rows = [data[s,g,a,h] for s in seeds]
            avg = [mean(x) for x in zip(*rows)]
            avg[3] /= 160
            print(h,g,name,*('%.4f'%x for x in avg))
for j,a in enumerate([0,1,4,2,5,3,0],1):
    diffs = []
    for s in seeds:
        delta = data[s,0,3,1][0]-data[s,int(j==6),a,1][0]
        if j==7:
            delta -= data[s,0,3,0][0]-data[s,0,0,0][0]
        diffs.append(delta)
    m = mean(diffs)
    width = 2.73*stdev(diffs)/16
    verdict = 'supported' if m>width else 'refuted' if m < -width else 'unresolved'
    print('P%d %.4f [%.4f, %.4f] %s'%(j,m,m-width,m+width,verdict))
