"""Run from examples/diversity-004 with Python 3 and g++."""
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

edit('int arm;', '''int arm;
int boundary[3];
bool reverse_now(int t){
    return (t>=boundary[0]) ^ (t>=boundary[1]) ^ (t>=boundary[2]);
}''')
edit('shift && t>=80','reverse_now(t)')

driver = r'''
int main(){
    init();
    for(int s=72400000;s<72400256;s++){
        World w(s);
        Rng timing{mt19937_64(s+1000000000)};
        int schedules[3][3]={{80,T,T},{32+timing.pick(97),T,T},
            {20+timing.pick(31),65+timing.pick(31),110+timing.pick(31)}};
        for(int g:{0,1})for(arm=0;arm<6;arm++){
            U prefix=0, fixed=0;
            auto run=[&](){return play(w,1,0,0,Hub,g,arm==1?Adaptive:Mapper);};
            for(int h=0;h<3;h++){
                copy_n(schedules[h],3,boundary);
                auto r=run();
                if(h==0){
                    prefix=r.p20; fixed=r.hash;
                    if(arm<2)cerr<<r.hash<<'\n';
                }
                assert(r.p20==prefix);
                if(arm!=3 && arm!=4)assert(!r.mixed);
                cout<<s<<','<<g<<','<<arm<<','<<h<<','<<r.finds<<','<<r.post<<','<<r.unique<<','<<r.mixed;
                for(int t:boundary)cout<<','<<t;
                cout<<'\n';
            }
            copy_n(schedules[0],3,boundary);
            if(s==72400000)assert(run().hash==fixed);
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
ref = src.decode().split('string batch(')[0].replace('struct Agent {','int arm, boundary[3]; struct Agent {')
ref = ref.replace('novel[r]*','(arm==1?1.:novel[r])*')
reference = run(ref + driver.replace('arm<6','arm<2').replace('r.mixed','0').replace('h<3','h<1'))
actual = run(core + driver)
assert reference.stderr == actual.stderr and len(actual.stderr.splitlines()) == 1024
data = {}
schedules = {}
with open('raw.csv','w',newline='') as out:
    writer = csv.writer(out,lineterminator='\n')
    writer.writerow(['seed','gpt','arm','schedule','finds','second','unique','mixed','t1','t2','t3'])
    for line in actual.stdout.splitlines():
        row = list(map(int,line.split(',')))
        s,g,a,h = key = tuple(row[:4])
        assert key not in data and schedules.setdefault((s,h),row[8:]) == row[8:]
        data[key] = row[4:8]
        writer.writerow(row)
assert len(data)==9216
seeds = range(72400000,72400256)
print('schedule gpt arm finds second unique mixed_fraction')
for h in range(3):
    for g in (0,1):
        for a,name in enumerate(arms):
            rows = [data[s,g,a,h] for s in seeds]
            avg = [mean(x) for x in zip(*rows)]
            avg[3] /= 160
            print(h,g,name,*('%.4f'%x for x in avg))

def contrasts(s):
    def f(a,h=2,g=0):
        return data[s,g,a,h][0]
    d = f(3,1)-f(2,1)
    return d,d-f(3,0)+f(2,0),f(3)-f(2),f(3)-f(5),f(3)-f(4),f(3)-f(3,2,1),f(2)-f(0)

for j,diffs in enumerate(zip(*(contrasts(s) for s in seeds)),1):
    m = mean(diffs)
    width = 2.73*stdev(diffs)/16
    verdict = 'supported' if m>width else 'refuted' if m < -width else 'unresolved'
    print('P%d %.4f [%.4f, %.4f] %s'%(j,m,m-width,m+width,verdict))
