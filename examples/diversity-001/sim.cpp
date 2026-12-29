// SKN-DIVERSITY-001. C++17. No external dependencies. See PLAN.md.
#include <algorithm>
#include <array>
#include <bitset>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <random>
#include <sstream>
#include <stdexcept>
#include <string>
#include <vector>
using namespace std;
#ifdef NDEBUG
#error "Assertions are required"
#endif
constexpr int W=64, N=W*W, A=8, T=160, FIRST=72140000;
enum {Scout,Hunter,Skeptic,Analyst,Pioneer,Mapper,Observer,Generalist,
      Fixed,RandomMix,Adaptive,Self,Switch,Teams};
enum {Hub,Silent,Ring};
const char* names[]={"scout","hunter","skeptic","analyst","pioneer","mapper","observer",
                     "generalist","fixed","random","adaptive","self","switch"};
const char* nets[]={"hub","silent","ring"};
constexpr double novel[]={.35,.02,.10,.10,.15,1,.10,.10};
constexpr double straight[]={.2,0,0,0,.06,.04,0,0};
constexpr double explore[]={.15,.02,.15,.08,.30,.08,.15,.15};
double table[128][4];
int nb[N][4];
using Eight=array<int,A>;
using U=uint64_t;
struct Rng {
    mt19937_64 g;
    double unit(){return (g()>>11)*0x1p-53;}
    int pick(int n){return int(unit()*n);}
    template<class X> void mix(X& x){
        for(int i=int(x.size()); i>1; --i) swap(x[i-1],x[pick(i)]);
    }
};
struct Draw {double explore, tie, link, role;};
struct World {
    int seed,freeCells=0;
    array<int,N> kind{};
    array<double,N> lottery{};
    array<double,4> rates{.55,.25,.10,.02};
    Eight starts{},fixed{},iid{},alive{};
    Draw draw[T][A];
    explicit World(int s):seed(s){
        Rng r{mt19937_64(s)};
        r.mix(rates);
        vector<int> center;
        for(int z=0;z<N;z++){
            kind[z]=r.unit()<.08 ? -1:r.pick(4);
            lottery[z]=r.unit();
            if(kind[z]<0)continue;
            ++freeCells;
            if(z%W>=26 && z%W<38 && z/W>=26 && z/W<38)center.push_back(z);
        }
        assert(center.size()>=A);
        r.mix(center);
        Eight order{};
        for(int i=0;i<A;i++){
            starts[i]=center[i]; fixed[i]=order[i]=i; iid[i]=r.pick(A); alive[i]=1;
        }
        r.mix(fixed); r.mix(order);
        alive[order[0]]=alive[order[1]]=0;
        for(auto& frame:draw) for(auto& d:frame)d={r.unit(),r.unit(),r.unit(),r.unit()};
    }
    // Reward access is confined to the environment, after simultaneous decisions.
    int reward(int z, bool reversed) const {
        int k=kind[z]; assert(k>=0);
        return lottery[z]<rates[reversed?3-k:k];
    }
};
struct Counts {
    double n[4]{}, y[4]{};
    void add(int k,int h){n[k]++;y[k]+=h;}
    double estimate(int k) const {return (y[k]+.5)/(n[k]+2);}
    void age(){for(int k=0;k<4;k++){n[k]*=.94;y[k]*=.94;}}
};
struct Agent {
    int pos=0, dir=-1, role=0, last=0;
    bitset<N> own,known;
    Counts all,fast,local;
    Eight moves{}, wins{};
    bool hear(int z,int k,int hit){
        if(known[z])return false;
        known.set(z); all.add(k,hit); fast.add(k,hit); return true;
    }
    void choose(double u){
        int m=0,opts[A]; double best=-1;
        for(int k=0;k<A;k++){
            double v=(wins[k]+2.)/(moves[k]+10.);
            if(v>best){best=v;m=0;}
            if(v==best)opts[m++]=k;
        }
        role=opts[int(u*m)];
    }
    // Only adjacent terrain, own memory, the common frozen table and current draws.
    int decide(const array<int,N>& kind,const Draw& d,bool gpt,bool collapse) const {
        const int r=collapse?Generalist:role;
        int opts[4],m=0,mask=0;
        for(int j=0;j<4;j++){
            int z=nb[pos][j];
            if(kind[z]>=0 && !own[z])opts[m++]=j;
        }
        if(!m)for(int j=0;j<4;j++)if(kind[nb[pos][j]]>=0)opts[m++]=j;
        if(!m)return -1;
        if(m==1 || d.explore<explore[r])return opts[int(d.tie*m)];
        if(gpt)for(int k=0;k<4;k++)mask=2*mask+(all.estimate(k)>=.25);
        int ties[4],count=0;
        double best=-1;
        for(int b=0;b<m;b++){
            int j=opts[b],z=nb[pos][j],k=kind[z];
            double score=all.estimate(k);
            switch(r){
                case Skeptic:score=.75*local.estimate(k)+.25*score;break;
                case Analyst:score=.5*(score+fast.estimate(k));break;
                case Pioneer:score+=.5/sqrt(all.n[k]+1);break;
                case Observer:score=fast.estimate(k);break;
            }
            if(gpt)score=.8*score+.2*table[8*mask+last][k];
            score+=novel[r]*(!known[z])+straight[r]*(j==dir);
            if(score>best+1e-12){best=score;count=0;}
            if(abs(score-best)<=1e-12)ties[count++]=j;
        }
        return ties[int(d.tie*count)];
    }
};
struct Result {
    int finds=0,post=0,late=0,unique=0,steps=0,sent=0,lost=0,down=0,learned=0;
    int changes=0,initial=0,finalRoles=0;
    array<int,A> blocks{},usage{};
    // Lightweight trajectory fingerprints for pairing checks. Archive uses SHA-256 separately.
    U hash=14695981039346656037ULL,p20=0,p80=0,p96=0;
    void log(int z,int hit){hash=(hash^U(2*(z+1)+hit))*1099511628211ULL;}
    string row(const World& w,int shift,int loss,int fail,int net,int gpt,int team) const {
        ostringstream o;
        o<<w.seed<<','<<shift<<','<<loss<<','<<fail<<','<<nets[net]<<','<<gpt<<','<<names[team]
         <<','<<finds<<','<<post<<','<<late<<','<<steps<<','<<unique<<','<<w.freeCells<<','<<steps-unique
         <<','<<sent<<','<<lost<<','<<down<<','<<learned<<','<<changes<<','<<initial<<','<<finalRoles;
        for(int x:blocks)o<<','<<x;
        for(int x:usage)o<<','<<x;
        o<<','<<hex<<p20<<','<<p80<<','<<p96<<','<<hash;
        return o.str();
    }
};
Result play(const World& w,int shift,int loss,int fail,int net,int gpt,int team,
            ostream* trace=nullptr,bool collapse=false){
    Agent a[A]; Result r;
    bitset<N> visited;
    for(int i=0;i<A;i++){
        a[i].pos=w.starts[i];
        a[i].role=team<A?team:team==Self?int(Generalist):team==RandomMix?w.iid[i]:w.fixed[i];
    }
    for(int t=0;t<T;t++){
        Eight move{}, fresh{}, hits{}, active{};
        bitset<A> roles;
        for(int i=0;i<A;i++){
            if(fail && t>=96 && !w.alive[i])continue;
            active[i]=1;
            Agent& b=a[i];
            const auto& d=w.draw[t][i];
            b.fast.age();
            if(t && t%20==0){
                int before=b.role;
                if(team==Adaptive || team==Self)b.choose(d.role);
                if(team==Switch)b.role=int(d.role*A);
                r.changes+=(before!=b.role);
            }
            roles.set(b.role);
            move[i]=b.decide(w.kind,d,gpt,collapse);
        }
        if(!t)r.initial=int(roles.count());
        if(t==T-1)r.finalRoles=int(roles.count());
        for(int i=0;i<A;i++){
            if(!active[i]){r.log(-1,0);continue;}
            Agent& b=a[i]; int j=move[i];
            if(j>=0)b.pos=nb[b.pos][j];
            b.dir=j;
            int z=b.pos,k=w.kind[z]; assert(k>=0);
            bool first=!visited[z];
            visited.set(z);
            int hit=hits[i]=first && w.reward(z,shift && t>=80);
            r.log(z,hit);
            ++r.steps; ++b.moves[b.role]; ++r.usage[b.role]; b.wins[b.role]+=hit;
            r.finds+=hit; r.blocks[t/20]+=hit;
            if(t>=80)r.post+=hit;
            if(t>=96)r.late+=hit;
            if(!b.own[z]){
                b.own.set(z); fresh[i]=1;
                b.last=2*k+hit; b.local.add(k,hit); b.hear(z,k,hit);
            }
            if(trace)*trace<<names[team]<<','<<t+1<<','<<i<<','<<z<<','<<hit<<','<<b.role<<','<<first<<'\n';
        }
        if(t==19)r.p20=r.hash;
        if(t==79)r.p80=r.hash;
        if(t==95)r.p96=r.hash;
        if(net==Silent)continue;
        for(int i=0;i<A;i++)if(fresh[i]){
            if(net==Hub){
                ++r.sent;
                if(loss && w.draw[t][i].link<.30){++r.lost;continue;}
            }
            for(int j=0;j<A;j++)if(active[j] && i!=j){
                if(net==Ring && (j+1)%A!=i && (i+1)%A!=j)continue;
                ++r.down;
                int z=a[i].pos;
                r.learned+=a[j].hear(z,w.kind[z],hits[i]);
            }
        }
    }
    r.unique=int(visited.count());
    assert(r.finds<=r.unique && r.unique<=r.steps);
    return r;
}
void init(){
    ifstream in("table.txt");
    for(auto& row:table){
        double s=0;
        for(double& v:row){if(!(in>>v) || !isfinite(v) || v<0)throw runtime_error("bad table");s+=v;}
        if(abs(s-1)>1e-5)throw runtime_error("bad row sum");
    }
    string extra; assert(!(in>>extra));
    for(int z=0;z<N;z++){
        nb[z][0]=z/W*W+(z+1)%W; nb[z][1]=z/W*W+(z+W-1)%W;
        nb[z][2]=(z+W)%N; nb[z][3]=(z+N-W)%N;
    }
}
string batch(int seed){
    World w(seed);
    ostringstream out;
    for(int shift:{0,1})for(int loss:{0,1})for(int fail:{0,1})for(int gpt:{0,1}){
        Result a[Teams];
        for(int team=0;team<Teams;team++){
            a[team]=play(w,shift,loss,fail,Hub,gpt,team);
            out<<a[team].row(w,shift,loss,fail,Hub,gpt,team)<<'\n';
        }
        assert(a[Adaptive].p20==a[Fixed].p20 && a[Switch].p20==a[Fixed].p20);
        assert(a[Self].p20==a[Generalist].p20);
        if(gpt && !loss && !fail){
            for(int net:{Silent,Ring})for(int team:{Generalist,Fixed,Adaptive})
                out<<play(w,shift,0,0,net,1,team).row(w,shift,0,0,net,1,team)<<'\n';
        }
    }
    auto same=play(w,1,0,0,Hub,1,Fixed,nullptr,true);
    assert(same.hash==play(w,1,0,0,Hub,1,Generalist).hash);
    auto one=play(w,1,0,0,Hub,1,Adaptive);
    auto other=play(w,0,1,1,Hub,0,Scout);
    auto two=play(w,1,0,0,Hub,1,Adaptive);
    assert(one.row(w,1,0,0,Hub,1,Adaptive)==two.row(w,1,0,0,Hub,1,Adaptive));
    assert(other.steps==1152);
    return out.str();
}
int main(){
    init();
    vector<string> rows(256);
    #pragma omp parallel for schedule(dynamic)
    for(int i=0;i<256;i++)rows[i]=batch(FIRST+i);
    ofstream raw("raw.csv");
    raw<<"seed,shift,loss,fail,net,gpt,team,finds,post,late,steps,unique,free,dup,up,lost,down,useful,changes,initial,final";
    for(int i=1;i<=8;i++)raw<<",b"<<i;
    for(int i=0;i<8;i++)raw<<",r"<<i;
    raw<<",p20,p80,p96,path\n";
    for(const string& s:rows)raw<<s;
    raw.close(); if(!raw)throw runtime_error("failed to write raw");
    World w(FIRST);
    ofstream tr("trace.csv"),env("world.csv");
    tr<<"team,tick,id,cell,hit,role,first\n";
    for(int team:{Generalist,Fixed,RandomMix,Adaptive,Self})
        play(w,1,0,0,Hub,1,team,&tr);
    env<<"cell,terrain,early,late,start_id\n";
    for(int z=0;z<N;z++){
        int k=w.kind[z];
        int id=int(find(w.starts.begin(),w.starts.end(),z)-w.starts.begin());
        env<<z<<','<<k<<','<<(k>=0 && w.reward(z,false))<<','<<(k>=0 && w.reward(z,true))<<','<<(id==8?-1:id)<<'\n';
    }
    tr.close();env.close(); assert(tr && env);
    cout<<"256 seeds x 220 conditions = 56320 scored runs. Collapse, restart and first role gates passed.\n";
}
