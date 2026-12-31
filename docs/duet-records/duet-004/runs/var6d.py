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
edit('struct Agent {\n','struct Agent {\n    Counts mine; Counts lostOwn[4]; Counts z4[4];\n') if core.count('struct Agent {\n')==1 else edit('struct Agent {','struct Agent { Counts mine; Counts lostOwn[4]; Counts z4[4];')
edit('double score=memory6.score(z,k);','int Fz=zone(z,32,32); double score=(policy==5||policy==10)?mine.estimate(k):policy==9?z4[Fz].estimate(k):policy==7?.5*(mine.estimate(k)+memory6.c[0][Fz].estimate(k)):policy==8?.5*(mine.estimate(k)+memory6.score(z,k)):memory6.score(z,k); if(policy==6){int q=zone(z,32,32);score=(memory6.c[0][q].y[k]+lostOwn[q].y[k]+.5)/(memory6.c[0][q].n[k]+lostOwn[q].n[k]+2);}')
edit('b.fast.age();','b.fast.age(); b.mine.age(); for(auto& c:b.lostOwn)c.age(); for(auto& c:b.z4)c.age();')
edit('r.log(z,hit);','if(!b.own[z]&&!b.known[z]){b.mine.add(k,hit);b.z4[zone(z,32,32)].add(k,hit);} if(first){if(w.draw[t][i].link<loss/100.)b.lostOwn[zone(z,32,32)].add(k,hit);} r.log(z,hit);')
edit('if(policy==2)return region(z);\n','if(policy==2)return region(z); if(policy==6||policy==7)return zone(z,32,32);\n')
edit('if(policy==3 && error[i]<error[best])best=i;','if((policy==3||policy==8) && error[i]<error[best])best=i;')
edit('int count()const{return policy>=3?9:1;}','int count()const{return (policy==3||policy==4||policy==8)?9:1;}')
drv=r'''
int main(){ init();
 for(int seed=72600000;seed<72600256;seed++){ World w(seed);env5.build(w); Rng r{mt19937_64(seed+4000000000ULL)}; X=22+r.pick(21);Y=22+r.pick(21);
  for(shape=0;shape<2;shape++)for(int loss:{0,30,60,90,100})for(policy=0;policy<11;policy++)cout<<seed<<','<<shape<<','<<loss<<','<<policy<<','<<play(w,0,loss,0,policy==10?Silent:Hub,0,Mapper).finds<<'\n'; } }
'''
with tempfile.TemporaryDirectory() as d:
    Path(d,'t.cpp').write_text(core+drv); Path(d,'table.txt').write_bytes(Path('../diversity-001/table.txt').read_bytes())
    subprocess.run(['g++','-O2','-std=c++17','t.cpp'],cwd=d,check=True); out=subprocess.run(['./a.out'],cwd=d,check=True,capture_output=True,text=True).stdout
Path('/root/scratch/skn/v/var6d.csv').write_text(out); D={}
for l in out.split():
    q,h,l_,a_,f=map(int,l.split(',')); D[q,h,l_,a_]=f
S=range(72600000,72600256); N='GFOLMPKQJZN'
pub={(int(r['seed']),int(r['shape']),int(r['loss']),N.index(r['arm'])):int(r['finds']) for r in csv.DictReader(open('raw.csv'))}
print('published totals reproduced',sum(D[k]==v for k,v in pub.items()),'of',len(pub))
def c(h,l,a,b):
    v=[D[s,h,l,N.index(a)]-D[s,h,l,N.index(b)] for s in S]; m=mean(v); q=2.9*stdev(v)/16; return f'{a}-{b} {m:+.2f} [{m-q:+.2f}, {m+q:+.2f}]'
for h in (0,1):
    for l in (0,30,60,90,100): print(['straight','wavy'][h],f'{l}%',' '.join(f'{N[a]} {mean(D[s,h,l,a] for s in S):.2f}' for a in range(11)))
for h in (0,1):
    for l in (0,30,60,90): print(['straight','wavy'][h],f'{l}%',c(h,l,'Q','P'),c(h,l,'Q','F'),c(h,l,'J','L'),c(h,l,'J','Q'),c(h,l,'Z','P'),c(h,l,'N','G'),c(h,l,'Q','O'))
