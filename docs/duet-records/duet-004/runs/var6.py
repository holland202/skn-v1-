"""DIVERSITY-006 on its own published seeds: the fixed rule guesses 32,32, the middle of the range the hidden borders are drawn from. What if the guess is off?"""
import subprocess,sys,os,tempfile,csv
from pathlib import Path
from statistics import mean,stdev
os.chdir('/root/scratch/skn/diversity-006')
b=Path('run.py').read_text(); core=subprocess.check_output([sys.executable,'-c',b.split('driver =')[0]+'\nprint(core)'],text=True)
def edit(o,n):
    global core
    assert core.count(o)==1,(o,core.count(o)); core=core.replace(o,n)
edit('int X,Y,shape,policy;','int X,Y,shape,policy,off=0;')
edit('if(policy==2)return region(z);','if(policy==2)return region(z);\n        if(policy==1&&off)return zone(((z/W+off)%W)*W+(z%W+off)%W,32,32);')
drv=r'''
int main(){ init();
 for(int seed=72600000;seed<72600256;seed++){ World w(seed);env5.build(w); Rng r{mt19937_64(seed+4000000000ULL)}; X=22+r.pick(21);Y=22+r.pick(21); shape=0;
  for(int loss:{0,30}){ policy=0;off=0; cout<<seed<<','<<loss<<",G,"<<play(w,0,loss,0,Hub,0,Mapper).finds<<'\n'; policy=1;
   for(off=0;off<=32;off+=4) cout<<seed<<','<<loss<<','<<off<<','<<play(w,0,loss,0,Hub,0,Mapper).finds<<'\n'; } } }
'''
with tempfile.TemporaryDirectory() as d:
    Path(d,'t.cpp').write_text(core+drv); Path(d,'table.txt').write_bytes(Path('../diversity-001/table.txt').read_bytes())
    subprocess.run(['g++','-O2','-std=c++17','t.cpp'],cwd=d,check=True); out=subprocess.run(['./a.out'],cwd=d,check=True,capture_output=True,text=True).stdout
Path('/root/scratch/skn/v/var6.csv').write_text(out); D={}
for l in out.split(): s,l_,a,f=l.split(','); D[int(s),int(l_),a]=int(f)
S=range(72600000,72600256); pub={(int(r['seed']),int(r['loss']),r['arm']):int(r['finds']) for r in csv.DictReader(open('raw.csv')) if r['shape']=='0'}
print('published totals reproduced',sum(D[s,l,a]==pub[s,l,b] for s in S for l in (0,30) for a,b in (('G','G'),('0','F'))),'of 1024')
for l in (0,30):
    for o in range(0,33,4):
        v=[D[s,l,str(o)]-D[s,l,'G'] for s in S]; m=mean(v); h=2.9*stdev(v)/16; print(f'loss {l}% borders off by {o:2d}: fixed minus global {m:+.2f} [{m-h:+.2f}, {m+h:+.2f}]')
