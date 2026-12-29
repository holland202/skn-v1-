"""Generate and check the separately preregistered follow-up. Run in this directory."""
import csv,hashlib,statistics as st,math,subprocess,tempfile
from pathlib import Path
from scipy.stats import t
if not __debug__:raise RuntimeError("Assertions required")
arms="generalist fixed adaptive mapper gentle_mapper fixed_map adaptive_map mapper_nogpt".split()
seeds=range(72150000,72150256)
source=Path("sim.cpp").read_text()
assert hashlib.sha256(source.encode()).hexdigest()=="f5b3a147664893dc3c8771e035e5a7dc3b513e988721bb201c01f9cd3f89c66f"
assert hashlib.sha256(Path("table.txt").read_bytes()).hexdigest()=="1cef1b7560356c182a325859a50587c1f0a6d220c0cb75e823a39e6d3f4150eb"
core=source.split("string batch(int seed)")[0]
# Keep the original simulation as a reference build. Change only the novelty
# coefficient in the intervention build. No agent can read the variant index.
driver=r"""
int main(){
    init();
    int which[8]={Generalist,Fixed,Adaptive,Mapper,Mapper,Fixed,Adaptive,Mapper};
    cout<<"seed,arm,finds,post,late,steps,unique,free,dup,up,lost,down,useful,changes,initial,final";
    for(int i=1;i<=8;i++)cout<<",b"<<i;
    for(int i=0;i<8;i++)cout<<",r"<<i;
    cout<<",p20,p80,p96,path\n";
    for(int s=72150000;s<72150256;s++){
        World w(s);
        for(int v=0;v<8;v++){
            int k=which[v];
            if(REFERENCE && v>=4 && v<=6)continue;
            VARIANT
            ofstream tr;
            bool record=(!REFERENCE && s==72150000);
            if(record)tr.open("frames"+to_string(v));
            auto r=play(w,1,0,0,Hub,v!=7,k,record?&tr:nullptr);
            auto row=r.row(w,1,0,0,Hub,v!=7,k);
            size_t i=0;
            for(int col=0;col<7;col++)i=row.find(',',i)+1;
            cout<<s<<','<<v<<','<<row.substr(i)<<'\n';
        }
    }
}
"""
def build(where,reference):
    code=core
    if not reference:
        assert code.count("novel[r]")==1
        code="int variant;\n"+code.replace("novel[r]","(variant==4?.10:(variant==5 || variant==6)?1.:novel[r])")
    code+=driver.replace("REFERENCE",str(int(reference))).replace("VARIANT","" if reference else "variant=v;")
    cpp=where/"runner.cpp"
    exe=where/"sim"
    cpp.write_text(code)
    subprocess.run(["g++","-O3","-ffp-contract=off","-std=c++17",str(cpp),"-o",str(exe)],check=True)
    return subprocess.check_output([str(exe)],cwd=where,text=True).splitlines()
def check(rows):
    assert len(rows)==2048
    assert {(int(r['seed']),r['arm']) for r in rows}=={(s,a) for s in seeds for a in arms}
    for row in rows:
        r={k:int(v) for k,v in row.items() if k not in ('arm','p20','p80','p96','path')}
        assert r['steps']==1280==r['dup']+r['unique']==sum(r[f'r{i}'] for i in range(8))
        assert 0<=r['finds']<=r['unique']<=r['up']<=r['steps']
        assert r['unique']<=r['free']<=4096 and r['down']==7*r['up']>=r['useful']>=0 and r['lost']==0
        assert sum(r[f'b{i}'] for i in range(1,9))==r['finds']
        assert sum(r[f'b{i}'] for i in range(5,9))==r['post']
        assert 0<=r['post']-r['late']<=128
def collect():
    with tempfile.TemporaryDirectory() as td:
        tmp=Path(td)
        (tmp/'table.txt').write_bytes(Path('table.txt').read_bytes())
        ref=build(tmp,True)
        actual=build(tmp,False)
        assert len(ref)==1281 and ref==[actual[0]]+[line for line in actual[1:] if int(line.split(',')[1]) in (0,1,2,3,7)]
        print("1280 unchanged arm rows identical to the reference build")
        rows=list(csv.DictReader(actual))
        for r in rows:r['arm']=arms[int(r['arm'])]
        check(rows)
        try:check([dict(rows[0],finds=str(int(rows[0]['finds'])+1))]+rows[1:])
        except AssertionError:print("Planted total refused")
        else:raise RuntimeError("corrupt total passed")
        with open("confirm.csv","w") as f:
            out=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n")
            out.writeheader();out.writerows(rows)
        with open("confirm_trace.csv","w") as f:
            print("team,tick,id,cell,hit,role,first",file=f)
            for i,a in enumerate(arms):
                lines=(tmp/f'frames{i}').read_text().splitlines()
                assert len(lines)==1280
                assert sum(int(x.split(',')[4]) for x in lines)==int(rows[i]['finds'])
                for line in lines:print(a+','+line.split(',',1)[1],file=f)
        return rows
def report(rows):
    grid={(int(r['seed']),r['arm']):r for r in rows}
    def values(a,field='finds'):return [int(grid[s,a][field]) for s in seeds]
    def mean(a,k):return st.mean(values(a,k))
    print("Arm, finds, duplicated moves, post-shift finds")
    for a in arms:print(a,mean(a,'finds'),mean(a,'dup'),mean(a,'post'))
    pairs=[(3,2),(3,4),(6,2),(3,6),(3,7)]
    with open('followup_scores.csv','w') as f:
        print("id,a,b,mean,lower,upper,verdict",file=f)
        for i,(j,k) in enumerate(pairs,1):
            a,b=arms[j],arms[k]
            diffs=[x-y for x,y in zip(values(a),values(b))]
            m=st.mean(diffs); h=t.ppf(.995,255)*st.stdev(diffs)/math.sqrt(256)
            lo,hi=m-h,m+h
            if i==5:status="support" if -3<lo and hi<3 else "refute" if hi< -3 or lo>3 else "unresolved"
            else:status="support" if lo>0 else "refute" if hi<0 else "unresolved"
            print(f"F{i} {a} - {b}: {m:+.3f} [{lo:+.3f}, {hi:+.3f}] {status}")
            print(i,a,b,m,lo,hi,status,sep=',',file=f)
if __name__=="__main__":report(collect())
