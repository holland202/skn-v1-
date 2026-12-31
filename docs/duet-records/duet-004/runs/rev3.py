import subprocess,tempfile,csv
from pathlib import Path
from statistics import mean,stdev
core=Path('/root/scratch/skn/diversity-001/sim.cpp').read_text().split('string batch(')[0]
with tempfile.TemporaryDirectory() as d:
    Path(d,'t.cpp').write_text(core+'int main(){for(int s=72300000;s<72300256;s++){World w(s);int b=0,q=0;for(int k=1;k<4;k++)if(w.rates[k]>w.rates[b])b=k;for(int k=0;k<4;k++)q+=w.rates[3-k]>=w.rates[3-b];cout<<s<<" "<<q<<"\\n";}}')
    subprocess.run(['g++','-O1','-std=c++17','t.cpp'],cwd=d,check=True); R=dict(map(int,l.split()) for l in subprocess.run(['./a.out'],cwd=d,capture_output=True,text=True).stdout.splitlines())
rows=list(csv.DictReader(open('/root/scratch/skn/diversity-003/raw.csv'))); print(rows[0].keys())
D={(int(r['seed']),r['shift'],r['gpt'],r['arm']):int(r['finds']) for r in rows}
for k in (2,3,4):
    s=[x for x in R if R[x]==k]; v=[D[x,'1','0','2']-D[x,'1','0','0'] for x in s]; print('003, old best becomes number',k,len(s),'maps: recent minus full',round(mean(v),2),'+/-',round(1.96*stdev(v)/len(v)**.5,2))
