"""Python 3, scipy, g++17. Pass path to pinned diversity-001 directory."""
import csv,hashlib,sys,tempfile,subprocess,statistics as st
from pathlib import Path
from scipy.stats import t
if not __debug__:raise RuntimeError("Assertions required")
src=Path(sys.argv[1])
code=(src/'sim.cpp').read_bytes()
table=(src/'table.txt').read_bytes()
assert hashlib.sha256(code).hexdigest()=='f5b3a147664893dc3c8771e035e5a7dc3b513e988721bb201c01f9cd3f89c66f'
assert hashlib.sha256(table).hexdigest()=='1cef1b7560356c182a325859a50587c1f0a6d220c0cb75e823a39e6d3f4150eb'
core=code.decode().split('string batch(')[0]
common="""
int arm;
double dis[3];
"""
new=core.replace('struct Agent {','''struct Agent {
    double bonus=.10;
    int reports[20]{}, pay[20]{}, observations[2]{}, successes[2]{};
''').replace('novel[r]*','(arm>=3?bonus:arm==2?1.:novel[r])*')
new=new.replace('int hit=hits[i]=','b.reports[t%20]=!b.known[z]; int hit=hits[i]=').replace('r.log(z,hit);','b.pay[t%20]=hit; r.log(z,hit);')
new=new.replace('if(t==19)r.p20=', '''
        if(arm>=3 && (t+1)%20==0){
            int n[8][2]{}, y[8][2]{};
            for(int i=0;i<8;i++){
                auto& b=a[i];
                for(int j=0;j<20;j++){
                    int k=b.reports[j];
                    b.observations[k]++;
                    b.successes[k]+=b.pay[arm==4?19-j:j];
                }
                int p=arm==5?0:i;
                for(int k=0;k<2;k++){
                    n[p][k]+=b.observations[k]; y[p][k]+=b.successes[k];
                }
            }
            int votes[8]{};
            for(int i=0;i<8;i++){
                int p=arm==5?0:i;
                auto rate=[&](int k){return (y[p][k]+1.)/(n[p][k]+4.);};
                a[i].bonus=clamp(.1+2*(rate(1)-rate(0)),0.,1.);
                for(int j=0;j<20;j++)votes[i]+=a[i].bonus>(2*j+1)/40.;
            }
            if(t==79||t==139||t==159){
                int gap=0;
                for(int i=0;i<8;i++)for(int j=0;j<i;j++)gap+=abs(votes[i]-votes[j]);
                dis[t==79?0:t==139?1:2]=gap/560.;
            }
        }
        if(t==19)r.p20=''')
driver=r"""
int main(){
 init();cout.precision(16);
 const char* labels[]={"frozen","mapper","adaptive_map","learn","sham","pooled"};
 for(int seed=72200000;seed<72200256;seed++){
    World w(seed);
    for(int s:{0,1})for(int g:{0,1})for(arm=0;arm<LIMIT;arm++){
        for(double& x:dis)x=0;
        int k=arm==1?Mapper:arm==2?Adaptive:Generalist;
        auto r=play(w,s,0,0,Hub,g,k);
        cout<<seed<<','<<s<<','<<g<<','<<labels[arm]<<','<<r.finds<<','<<r.post<<','<<1280-r.unique<<','<<r.sent+r.down
        <<','<<r.p20<<','<<r.p80<<','<<r.hash<<','<<dis[0]<<','<<dis[1]<<','<<dis[2];
        for(int x:r.blocks)cout<<','<<x;
        cout<<'\n';
    }
 }
}
"""
def compile_run(tmp,s,limit):
    f=tmp/'runner.cpp'
    f.write_text(common+s+driver.replace('LIMIT',str(limit)))
    exe=tmp/'runner'
    subprocess.run(['g++','-O3','-ffp-contract=off','-std=c++17',str(f),'-o',str(exe)],check=True)
    return subprocess.check_output([str(exe)],cwd=tmp)
def simulate():
    with tempfile.TemporaryDirectory() as td:
        tmp=Path(td)
        (tmp/'table.txt').write_bytes(table)
        ref=compile_run(tmp,core.replace('novel[r]','(arm==2?1.:novel[r])'),3)
        actual=compile_run(tmp,new,6)
        assert actual==subprocess.check_output([str(tmp/'runner')],cwd=tmp)
        assert [l for j,l in enumerate(actual.splitlines()) if j%6<3]==ref.splitlines()
        print('3072 baseline rows agree, repeat byte-identical')
        head='seed,shift,gpt,arm,finds,post,dup,transfers,p20,p80,path,d80,d140,d160,b1,b2,b3,b4,b5,b6,b7,b8\n'
        Path('raw.csv').write_bytes(head.encode()+actual)
def verify(rows):
    assert len(rows)==6144
    data={(int(r['seed']),int(r['shift']),int(r['gpt']),r['arm']):r for r in rows}
    assert len(data)==6144
    for seed in range(72200000,72200256):
        for s in (0,1):
            for g in (0,1):
                for arm in 'frozen mapper adaptive_map learn sham pooled'.split():
                    r=data[seed,s,g,arm]
                    b=[int(r[f'b{i}']) for i in range(1,9)]
                    assert int(r['finds'])==sum(b)<=1280-int(r['dup'])
                    assert int(r['post'])==sum(b[4:])
                    assert r['p80']==data[seed,0,g,arm]['p80']
                    if arm in ['learn','sham','pooled']:assert r['p20']==data[seed,s,g,'frozen']['p20']
                    if arm in ['frozen','pooled']:assert all(float(r[k])==0 for k in ('d80','d140','d160'))
    return data
if __name__=='__main__':
    simulate()
    rows=list(csv.DictReader(open('raw.csv')))
    data=verify(rows)
    try:verify([dict(rows[0],finds=9999)]+rows[1:])
    except AssertionError:print('Planted false total refused')
    else:raise RuntimeError('Corruption accepted')
    for s in (0,1):
        for g in (0,1):
            def v(a,k):return [float(data[i,s,g,a][k]) for i in range(72200000,72200256)]
            for a in 'frozen mapper adaptive_map learn sham pooled'.split():
                print(s,g,a,*[round(st.mean(v(a,k)),5) for k in 'finds post dup transfers d80 d140 d160'.split()])
    for j,(a,b) in enumerate([('learn','sham'),('learn','frozen'),('learn','sham'),('learn','pooled'),('mapper','learn')],1):
        k='d160' if j==1 else 'finds'
        d=[x-y for x,y in zip(v(a,k),v(b,k))]
        m=st.mean(d);h=t.ppf(.995,255)*st.stdev(d)/16
        print(j,a,b,k,round(m,6),round(m-h,6),round(m+h,6),'support' if m>h else 'refute' if m < -h else 'unresolved')
