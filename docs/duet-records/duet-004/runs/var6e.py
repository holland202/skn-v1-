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
edit('straight[r]*(j==dir)','straightNow*(j==dir)')
edit('double table[128][4];','double table[128][4]; double straightNow=.04;')
edit('int count()const{return policy>=3?9:1;}','int count()const{return (policy==3||policy==4||policy==8)?9:1;}')
drv=r'''
int main(){ init(); for(double b:{0.,.04,.08,.16,.32}){ straightNow=b;
 for(int seed=72600000;seed<72600256;seed++){ World w(seed);env5.build(w); Rng r{mt19937_64(seed+4000000000ULL)}; X=22+r.pick(21);Y=22+r.pick(21);
  for(shape=0;shape<1;shape++)for(int loss:{0,30,90,100})for(int pp:{0,1,2,3,5,7}){policy=pp; cout<<b<<','<<seed<<','<<shape<<','<<loss<<','<<policy<<','<<play(w,0,loss,0,policy==10?Silent:Hub,0,Mapper).finds<<'\n';} } } }
'''
with tempfile.TemporaryDirectory() as d:
    Path(d,'t.cpp').write_text(core+drv); Path(d,'table.txt').write_bytes(Path('../diversity-001/table.txt').read_bytes())
    subprocess.run(['g++','-O2','-std=c++17','t.cpp'],cwd=d,check=True); out=subprocess.run(['./a.out'],cwd=d,check=True,capture_output=True,text=True).stdout
Path('/root/scratch/skn/v/var6e.csv').write_text(out); D={}
for l in out.split():
    b,q,h,l_,a_,f=l.split(','); D[float(b),int(q),int(l_),'GFOLMPKQ'[int(a_)]]=int(f)
S=range(72600000,72600256); B=(0.,.04,.08,.16,.32)
for l in (0,30,90,100):
    for b in B:
        t=f'loss {l:3d}% straight {b:.2f}  '+' '.join(f'{a} {mean(D[b,s,l,a] for s in S):.2f}' for a in 'GFOLPQ')
        for x,y in ('FG','LG','PG','PF','QP','OF'):
            v=[D[b,s,l,x]-D[b,s,l,y] for s in S]; m=mean(v); q=2.9*stdev(v)/16; t+=f' | {x}-{y} {m:+.1f} [{m-q:+.1f}, {m+q:+.1f}]'
        print(t)
