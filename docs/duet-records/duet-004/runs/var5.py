"""Variants of DIVERSITY-005 on its own published seeds. Uses the study's builder unchanged, then adds arms 12..17 to the primary world, GPT off."""
import subprocess,sys,os,tempfile,re
from pathlib import Path
os.chdir('/root/scratch/skn/diversity-005')
b=Path('run.py').read_text().split('driver =')[0]
core=subprocess.check_output([sys.executable,'-c',b+'\nprint(core)'],text=True)
def edit(o,n,c=1):
    global core
    assert core.count(o)==c,(o,core.count(o)); core=core.replace(o,n)
# 12 global, clean labels | 13 regional recent, borders moved | 14 private Bayesian, borders moved | 15 pooled Bayesian without regions | 16 regional recent, labels as the global arm gets them (own first visit per agent copy)
edit('int region(int z){return (z%W>=32)+2*(z/W>=32);}','extern int arm; int region(int z){return (z%W>=32)+2*(z/W>=32);} int gone(int z){int x=(z%W+16)%W,y=(z/W+16)%W;return (x>=32)+2*(y>=32);}')
edit('if(arm==1)for(auto& c:counts)c.age();','if(arm==1||arm==12||arm==13)for(auto& c:counts)c.age();')
edit('if(arm==4)for(auto& b:pool)b.age();','if(arm==4||arm==15)for(auto& b:pool)b.age();')
edit('bool privateModel()const{return arm==3 || arm==5 || arm>=7;}','bool privateModel()const{return arm==3 || arm==5 || (arm>=7&&arm<12) || arm==14;}')
edit('int q=region(z);\n        if(arm==0)return recent.estimate(k);','int q=(arm==13||arm==14)?gone(z):region(z);\n        if(arm==12)return hub.counts[0].estimate(k);if(arm==13)return hub.counts[q].estimate(k);if(arm==15)return hub.pool[0].estimate(k);\n        if(arm==0)return recent.estimate(k);')
edit('int q=region(z);\n        if(arm==1)hub','int q=(arm==13||arm==14)?gone(z):region(z);\n        if(arm==12)hub.counts[0].add(k,hit);if(arm==13)hub.counts[q].add(k,hit);if(arm==15)hub.pool[0].add(k,hit);\n        if(arm==1)hub')
edit('double chance=arm<7?1.:','double chance=(arm<7||arm==14)?1.:')
# count what the global arm stores wrongly: own first visit, not known, but not the team's first
edit('if(!b.own[z]){','if(!b.own[z]){ stored+=!b.known[z]; wrong+=(!b.known[z] && !first); wrongHit+=(!b.known[z]&&!first&&w.lottery[z]<env5.rates[region(z)][shift==2&&t>=env5.times[region(z)][0]][k]);')
edit('struct Agent {\n    Memory memory;','long stored=0,wrong=0,wrongHit=0;\nstruct Agent {\n    Memory memory;')
drv=r'''
int main(){ init();prepare();
 for(int s=72500000;s<72500512;s++){ World w(s);env5.build(w);
  for(arm=0;arm<16;arm++){ if(arm==2||(arm>=5&&arm<12))continue; stored=wrong=wrongHit=0; auto r=play(w,2,0,0,Hub,0,Mapper);
   cout<<s<<','<<arm<<','<<r.finds<<','<<r.unique<<','<<stored<<','<<wrong<<','<<wrongHit<<','<<hex<<r.hash<<dec<<'\n'; } } }
'''
with tempfile.TemporaryDirectory() as d:
    Path(d,'t.cpp').write_text(core+drv); Path(d,'table.txt').write_bytes(Path('../diversity-001/table.txt').read_bytes())
    subprocess.run(['g++','-O2','-std=c++17','t.cpp'],cwd=d,check=True)
    out=subprocess.run(['./a.out'],cwd=d,check=True,capture_output=True,text=True).stdout
Path('/root/scratch/skn/v/var5.csv').write_text(out)
from statistics import mean,stdev
D={}
for l in out.split(): 
    p=l.split(','); D[int(p[0]),int(p[1])]=list(map(int,p[2:7]))+[p[7]]
S=range(72500000,72500512)
# control: published arms come back with the same path
import csv
pub={}
for i in range(4):
    for r in csv.DictReader(open(f'raw{i}.csv')):
        if r['world']=='2' and r['gpt']=='0': pub[int(r['seed']),int(r['arm'])]=(int(r['finds']),r['path'])
print('published paths reproduced',sum(D[s,a][5]==pub[s,a][1] for s in S for a in (0,1,3,4)),'of',4*512)
N={0:'global (published)',1:'regional recent',3:'private Bayes',4:'pooled Bayes',12:'global, clean labels',13:'regional recent, borders moved 16',14:'private Bayes, borders moved 16',15:'pooled Bayes, no regions'}
for a in N: print(f'{N[a]:36s} finds {mean(D[s,a][0] for s in S):.2f}')
st=[sum(D[s,0][k] for s in S) for k in (2,3,4)]; print('global arm: own records',st[0],'not the team\'s first',st[1],f'{100*st[1]/st[0]:.2f}%','of these really a find',st[2])
def c(a,b):
    v=[D[s,a][0]-D[s,b][0] for s in S]; m=mean(v); h=2.9*stdev(v)/len(v)**.5; print(f'{N[a]} minus {N[b]}: {m:+.2f} [{m-h:+.2f}, {m+h:+.2f}]')
for a,b in ((3,0),(12,0),(3,12),(1,0),(1,12),(13,0),(13,12),(14,0),(14,12),(15,0),(15,12),(4,15)): c(a,b)
