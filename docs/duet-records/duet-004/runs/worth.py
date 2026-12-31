"""Rescore 001, 005, 006 on their published seeds: finds against the expected finds of the same paths."""
import subprocess,sys,os,tempfile,math
from pathlib import Path
from statistics import mean,stdev
R='/root/scratch/skn/'
def build(d):
    os.chdir(R+d); return subprocess.check_output([sys.executable,'-c',Path('run.py').read_text().split('driver =')[0]+'\nprint(core)'],text=True)
def go(core,main):
    with tempfile.TemporaryDirectory() as d:
        Path(d,'t.cpp').write_text(core+main); Path(d,'table.txt').write_bytes(Path(R+'diversity-001/table.txt').read_bytes())
        subprocess.run(['g++','-O2','-std=c++17','t.cpp'],cwd=d,check=True); return subprocess.run(['./a.out'],cwd=d,check=True,capture_output=True,text=True).stdout.split('\n')[:-1]
def ins(core,rate):
    for o,n in (('int finds=0','double worth=0,late80=0; int finds=0'),('r.log(z,hit);','if(first){double q=%s; r.worth+=q; if(t>=80)r.late80+=q;} r.log(z,hit);'%rate)):
        assert core.count(o)==1,o; core=core.replace(o,n)
    return core
R5='[&]{ if(!shift)return w.rates[t>=80?3-k:k]; int Q=region(z),n=0; if(shift==2)n=t>=env5.times[Q][0]; if(shift==3)for(int j=1;j<=3;j++)if(t>=env5.times[Q][j])n=j+1; return env5.rates[Q][n][k]; }()'
R6='env5.rates[region(z)][t>=env5.times[region(z)][0]][k]'; R1='w.rates[shift&&t>=80?3-k:k]'
def show(name,f,g,z,th=0):
    a=[]
    for v in (f,g): m=mean(v); h=z*stdev(v)/len(v)**.5; a.append((m,h,'supported' if m-h>th else 'refuted' if m+h<th else 'unresolved'))
    print(f'{name:34s} finds {a[0][0]:+7.2f} +/- {a[0][1]:5.2f} {a[0][2]:10s} | worth {a[1][0]:+7.2f} +/- {a[1][1]:5.2f} {a[1][2]:10s} {"<<" if a[0][2]!=a[1][2] else ""} width x{a[0][1]/a[1][1]:.2f}')
fm="<<' '<<r.finds<<' '<<r.post<<' '<<r.worth<<' '<<r.late80<<'\\n'"
# 001
core=ins(Path(R+'diversity-001/sim.cpp').read_text().split('string batch(')[0],R1)
o=go(core,'int main(){init();cout.precision(12);for(int s=72140000;s<72140256;s++){World w(s);for(int h:{0,1})for(int st:{0,1})for(int g:{0,1})for(int m=0;m<Teams;m++){if(st&&!(h&&g))continue;auto r=play(w,h,st,st,Hub,g,m);cout<<s<<" "<<h<<" "<<st<<" "<<g<<" "<<m'+fm+';}}}')
D={}
for l in o: p=l.split(); D[tuple(map(int,p[:5]))]=list(map(float,p[5:]))
S=range(72140000,72140256); G,F,RM,AD,SE,SW=7,8,9,10,11,12
def two(f): return [f(s,0) for s in S],[f(s,2) for s in S]
q=lambda s,m,i,h=1,st=0,g=1:D[s,h,st,g,m][i]
H=lambda s,i,h:sum(q(s,m,i,h) for m in range(8))/8
C=[('001 P1 mix helps more after change',lambda s,i:q(s,F,i+1)-H(s,i+1,1)-q(s,F,i+1,0)+H(s,i+1,0),1.969),('001 P2',lambda s,i:q(s,F,i)-q(s,G,i),2.71),('001 P3 adaptive - fixed, late',lambda s,i:q(s,AD,i+1)-q(s,F,i+1),2.71),('001 P4',lambda s,i:q(s,SE,i+1)-q(s,G,i+1),2.71),('001 P5 fixed - random mix',lambda s,i:q(s,F,i)-q(s,RM,i),2.71),('001 P6 GPT on - off',lambda s,i:q(s,AD,i)-q(s,AD,i,g=0),2.71),('001 P7 adaptive - random switch',lambda s,i:q(s,AD,i+1)-q(s,SW,i+1),2.71),('001 P8',lambda s,i:q(s,F,i,st=1)-q(s,G,i,st=1),2.71)]
for n,f,z in C: show(n,*two(f),z)
# 005
core=ins(build('diversity-005'),R5)
o=go(core,'int main(){init();prepare();cout.precision(12);for(int s=72500000;s<72500512;s++){World w(s);env5.build(w);for(int g:{0,1})for(arm=0;arm<(g?7:12);arm++)for(int h=0;h<4;h++){if(arm>=7&&h!=2)continue;auto r=play(w,h,0,0,Hub,g,Mapper);cout<<s<<" "<<h<<" "<<g<<" "<<arm'+fm+';}}}')
D={}
for l in o: p=l.split(); D[tuple(map(int,p[:4]))]=list(map(float,p[4:]))
S=range(72500000,72500512); f=lambda s,a,i,h=2,g=0:D[s,h,g,a][i]
C=[('P1 (>5)',lambda s,i:f(s,3,i)-f(s,0,i))]+[('P%d private - arm %d'%(n,a),lambda s,i,a=a:f(s,3,i)-f(s,a,i)) for n,a in ((2,1),(3,2),(4,4),(5,5),(6,6))]+[('P7',lambda s,i:f(s,3,i,3)-f(s,0,i,3)),('P8',lambda s,i:f(s,3,i,1)-f(s,0,i,1)),('P9',lambda s,i:f(s,3,i,2,1)-f(s,0,i,2,1)),('P10 GPT on - off',lambda s,i:f(s,3,i,2,1)-f(s,3,i)),('P11',lambda s,i:f(s,3,i)-f(s,0,i)-f(s,3,i,0)+f(s,0,i,0)),('A both - neither',lambda s,i:f(s,10,i)-f(s,7,i)),('B incentive, unequal',lambda s,i:f(s,10,i)-f(s,9,i)),('C unequal, incentive',lambda s,i:f(s,10,i)-f(s,8,i)),('D interaction',lambda s,i:f(s,10,i)-f(s,9,i)-f(s,8,i)+f(s,7,i)),('F both - wrong feedback',lambda s,i:f(s,10,i)-f(s,11,i)),('G both - private',lambda s,i:f(s,10,i)-f(s,3,i)),('H both - global',lambda s,i:f(s,10,i)-f(s,0,i))]
for n,c,*_ in C: show('005 '+n,*two(c),2.9,5 if '(>5)' in n else 0)
# 006
core=ins(build('diversity-006'),R6)
o=go(core,'int main(){init();cout.precision(12);for(int s=72600000;s<72600256;s++){World w(s);env5.build(w);Rng r0{mt19937_64(s+4000000000ULL)};X=22+r0.pick(21);Y=22+r0.pick(21);for(shape=0;shape<2;shape++)for(int l:{0,30,60,90})for(policy=0;policy<5;policy++){auto r=play(w,0,l,0,Hub,0,Mapper);cout<<s<<" "<<shape<<" "<<l<<" "<<policy'+fm+';}}}')
D={}
for l in o: p=l.split(); D[tuple(map(int,p[:4]))]=list(map(float,p[4:]))
S=range(72600000,72600256); f=lambda s,a,i,l=30,h=0:D[s,h,l,'GFOLM'.index(a)][i]
C=[('P1 (>5)',lambda s,i:f(s,'L',i)-f(s,'G',i)),('P2 learned - fixed',lambda s,i:f(s,'L',i)-f(s,'F',i)),('P3 learned - average',lambda s,i:f(s,'L',i)-f(s,'M',i)),('P4',lambda s,i:f(s,'O',i)-f(s,'L',i)),('P5',lambda s,i:f(s,'L',i,60)-f(s,'G',i,60)),('P6',lambda s,i:f(s,'L',i,90)-f(s,'G',i,90)),('P7',lambda s,i:f(s,'L',i,0)-f(s,'L',i)),('P8',lambda s,i:f(s,'L',i,h=1)-f(s,'G',i,h=1)),('P9 learned - fixed, wavy',lambda s,i:f(s,'L',i,h=1)-f(s,'F',i,h=1)),('P10 gain at 0% - gain at 60%',lambda s,i:f(s,'L',i,0)-f(s,'G',i,0)-f(s,'L',i,60)+f(s,'G',i,60)),('P11',lambda s,i:f(s,'F',i)-f(s,'G',i))]
for n,c in C: show('006 '+n,*two(c),2.9,5 if '(>5)' in n else 0)
