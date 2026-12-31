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
edit('if(arm==2)for(auto& c:counts)c.age();','if(arm==2||arm==17)for(auto& c:counts)c.age();')
edit('if(arm==4)for(auto& b:pool)b.age();','if(arm==4||arm==15)for(auto& b:pool)b.age();')
edit('bool privateModel()const{return arm==3 || arm==5 || arm>=7;}','bool privateModel()const{return arm==3 || arm==5 || (arm>=7&&arm<12) || arm==14 || arm==16;}')
edit('int q=region(z);\n        if(arm==0)return recent.estimate(k);','int q=(arm==13||arm==14)?gone(z):(arm==16||arm==17)?0:region(z);\n        if(arm==12)return hub.counts[0].estimate(k);if(arm==13)return hub.counts[q].estimate(k);if(arm==15)return hub.pool[0].estimate(k);if(arm==17)return counts[0].estimate(k);\n        if(arm==0)return recent.estimate(k);')
edit('int q=region(z);\n        if(arm==1)hub','int q=(arm==13||arm==14)?gone(z):(arm==16||arm==17)?0:region(z);\n        if(arm==12)hub.counts[0].add(k,hit);if(arm==13)hub.counts[q].add(k,hit);if(arm==15)hub.pool[0].add(k,hit);if(arm==17)counts[0].add(k,hit);\n        if(arm==1)hub')
edit('double chance=arm<7?1.:','double chance=(arm<7||arm==14||arm==16)?1.:')
# count what the global arm stores wrongly: own first visit, not known, but not the team's first
edit('if(!b.own[z]){','if(!b.own[z]){ stored+=!b.known[z]; wrong+=(!b.known[z] && !first); wrongHit+=(!b.known[z]&&!first&&w.lottery[z]<env5.rates[region(z)][shift==2&&t>=env5.times[region(z)][0]][k]);')
edit('struct Agent {\n    Memory memory;','long stored=0,wrong=0,wrongHit=0;\nstruct Agent {\n    Memory memory;')
drv=r'''
int main(){ init();prepare();
 for(int s=72500000;s<72500512;s++){ World w(s);env5.build(w);
  for(int h=0;h<4;h++)for(arm=0;arm<18;arm++){ if((arm>=5&&arm<12)||arm==12||arm==13||arm==15)continue; auto r=play(w,h,0,0,Hub,0,Mapper);
   cout<<s<<','<<h<<','<<arm<<','<<r.finds<<','<<r.unique<<'\n'; } } }
'''
with tempfile.TemporaryDirectory() as d:
    Path(d,'t.cpp').write_text(core+drv); Path(d,'table.txt').write_bytes(Path('../diversity-001/table.txt').read_bytes())
    subprocess.run(['g++','-O2','-std=c++17','t.cpp'],cwd=d,check=True)
    out=subprocess.run(['./a.out'],cwd=d,check=True,capture_output=True,text=True).stdout

from statistics import mean,stdev
Path('/root/scratch/skn/v/var5b.csv').write_text(out)
D={}
for l in out.split():
    a,h,b_,f,u=map(int,l.split(',')); D[a,h,b_]=(f,u)
S=range(72500000,72500512)
import csv
pub={}
for i in range(4):
    for r in csv.DictReader(open(f'raw{i}.csv')):
        if r['gpt']=='0': pub[int(r['seed']),int(r['world']),int(r['arm'])]=int(r['finds'])
print('published totals reproduced',sum(D[s,h,a][0]==pub[s,h,a] for s in S for h in range(4) for a in range(5)),'of',512*20)
N={0:'global recent',1:'shared regional',2:'private recent, regions',3:'private Bayes, regions',4:'pooled Bayes, regions',14:'private Bayes, borders moved',16:'private Bayes, no regions',17:'private recent, no regions'}
W=['one change everywhere','static regions','one redraw per region','three redraws per region']
for h in range(4):
    print('##',W[h])
    for a in N:
        v=[D[s,h,a][0]-D[s,h,0][0] for s in S]; m=mean(v); q=2.9*stdev(v)/len(v)**.5
        print(f'  {N[a]:30s} finds {mean(D[s,h,a][0] for s in S):.2f}  cells {mean(D[s,h,a][1] for s in S):.1f}  minus global {m:+.2f} [{m-q:+.2f}, {m+q:+.2f}]')
def c(h,a,b):
    v=[D[s,h,a][0]-D[s,h,b][0] for s in S]; m=mean(v); q=2.9*stdev(v)/len(v)**.5; print(W[h],'|',N[a],'minus',N[b],f'{m:+.2f} [{m-q:+.2f}, {m+q:+.2f}]')
for h in (1,2,3): c(h,3,16); c(h,2,17); c(h,16,14)
