import subprocess,sys,os,tempfile
from pathlib import Path
from statistics import mean,stdev
R='/root/scratch/skn/'; core=Path(R+'diversity-001/sim.cpp').read_text().split('string batch(')[0]
def edit(o,n):
    global core
    assert core.count(o)==1,(o,core.count(o)); core=core.replace(o,n)
edit('struct Agent {','''int side=32,policy=0,sched=0; double fade=.94; array<double,4> PR[256][2]; int PT[256];
int patch(int z){return (z%W)/side+(W/side)*((z/W)/side);}
Counts HG; vector<Counts> HO;
struct Agent { Counts mine;''')
edit('int opts[4],m=0,mask=0;','int opts[4],m=0,mask=0; if(0)mask=1;')
edit('double score=all.estimate(k);','double score=policy==0?HG.estimate(k):policy==1?mine.estimate(k):policy==2?.5*(mine.estimate(k)+HG.estimate(k)):HO[patch(z)].estimate(k);')
edit('Agent a[A]; Result r;','Agent a[A]; Result r; HG=Counts{}; HO.assign((W/side)*(W/side),Counts{}); auto age=[&](Counts& c){for(int k=0;k<4;k++){c.n[k]*=fade;c.y[k]*=fade;}};')
edit('Eight move{},','age(HG); for(auto& c:HO)age(c); for(auto& b:a)age(b.mine); Eight move{},')
edit('w.reward(z,shift && t>=80)','(w.lottery[z]<PR[patch(z)][sched&&t>=PT[patch(z)]][w.kind[z]])')
edit('r.log(z,hit);','if(!b.own[z]&&!b.known[z])b.mine.add(k,hit); if(first){HG.add(k,hit);HO[patch(z)].add(k,hit);} r.log(z,hit);')
main=r'''
void draw(const World& w){ Rng r{mt19937_64(w.seed+2000000000ULL)}; int n=(W/side)*(W/side); for(int q=0;q<n;q++){ PR[q][0]=w.rates;r.mix(PR[q][0]); PT[q]=40+r.pick(81); PR[q][1]=w.rates;r.mix(PR[q][1]); } }
int main(){ init(); for(int s=72500000;s<72500256;s++){ World w(s);
  sched=0; for(int sd:{4,8,16,32,64}){ side=sd; draw(w); for(policy=0;policy<4;policy++)cout<<"p "<<s<<' '<<sd<<' '<<policy<<' '<<play(w,0,0,0,Hub,0,Mapper).finds<<'\n'; }
  sched=1; side=32; for(double f:{.80,.88,.94,.97,.99,1.}){ fade=f; draw(w); for(policy=0;policy<4;policy++)cout<<"f "<<s<<' '<<f<<' '<<policy<<' '<<play(w,0,0,0,Hub,0,Mapper).finds<<'\n'; } fade=.94; } }
'''
with tempfile.TemporaryDirectory() as d:
    Path(d,'t.cpp').write_text(core+main); Path(d,'table.txt').write_bytes(Path(R+'diversity-001/table.txt').read_bytes())
    subprocess.run(['g++','-O2','-std=c++17','t.cpp'],cwd=d,check=True); out=subprocess.run(['./a.out'],cwd=d,check=True,capture_output=True,text=True).stdout
D={}
for l in out.splitlines(): t,s,x,p,f=l.split(); D[t,x,int(p),int(s)]=int(f)
S=range(72500000,72500256); N='GPQO'
def c(t,x,a,b,x2=None): v=[D[t,x,a,s]-D[t,x2 or x,b,s] for s in S]; m=mean(v); q=2.9*stdev(v)/16; return f'{m:+.1f} [{m-q:+.1f}, {m+q:+.1f}]'
for t,X in (('p',('4','8','16','32','64')),('f',('0.8','0.88','0.94','0.97','0.99','1'))):
    for x in X: print('patch side' if t=='p' else 'fading',x,' '.join(f'{N[p]} {mean(D[t,x,p,s] for s in S):.2f}' for p in range(4)),'| P-G',c(t,x,1,0),'| Q-G',c(t,x,2,0),'| O-P',c(t,x,3,1))
X=('0.8','0.88','0.94','0.97','0.99','1'); bp,bg=(max(X,key=lambda x:mean(D['f',x,p,s] for s in S)) for p in (1,0)); print('best P',bp,'best G',bg,'P-G',c('f',bp,1,0,bg))
