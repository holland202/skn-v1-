// SKN-DIVERSITY-007 simulator, development version. C++17, no dependencies.
// World generator, movement rule and draws are those of SKN-DIVERSITY-001/005/006; memory and reporting are new.
#include <algorithm>
#include <array>
#include <bitset>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <random>
#include <string>
#include <vector>
using namespace std;
constexpr int W=64,N=W*W,A=8,T=160,CAND=17;
using U=uint64_t;
struct Rng{ mt19937_64 g; double unit(){return (g()>>11)*0x1p-53;} int pick(int n){return int(unit()*n);}
    template<class X> void mix(X& x){for(int i=int(x.size());i>1;--i)swap(x[i-1],x[pick(i)]);} };
int nb[N][4];
struct Draw{double explore,tie,link,role;};
struct World{
    int seed; array<int,N> kind{}; array<double,N> lottery{}; array<double,4> rates{.55,.25,.10,.02}; array<int,A> starts{}; Draw draw[T][A];
    array<double,4> rate[4][2]; int change[4]; int X,Y,ox,oy; array<int,N> region{};
    World(int s,char type):seed(s){
        Rng r{mt19937_64(s)}; r.mix(rates); vector<int> center;
        for(int z=0;z<N;z++){ kind[z]=r.unit()<.08?-1:r.pick(4); lottery[z]=r.unit(); if(kind[z]>=0&&z%W>=26&&z%W<38&&z/W>=26&&z/W<38)center.push_back(z); }
        assert(center.size()>=A); r.mix(center);
        array<int,A> fixed{},order{};
        for(int i=0;i<A;i++){starts[i]=center[i];fixed[i]=order[i]=i;r.pick(A);}
        r.mix(fixed);r.mix(order);
        for(auto& f:draw)for(auto& d:f)d={r.unit(),r.unit(),r.unit(),r.unit()};
        Rng v{mt19937_64(s+2000000000ULL)};
        for(int q=0;q<4;q++){ auto next=[&]{auto x=rates;v.mix(x);return x;};
            rate[q][0]=next(); change[q]=40+v.pick(81); rate[q][1]=next(); for(int j=0;j<3;j++){v.pick(31);next();} }
        Rng b{mt19937_64(s+4000000000ULL)}; X=22+b.pick(21);Y=22+b.pick(21);
        Rng o{mt19937_64(s+5000000000ULL)}; ox=o.pick(W);oy=o.pick(W);
        if(type!='B')ox=oy=0;
        for(int z=0;z<N;z++)region[z]=type=='C'?0:((z%W-ox+W)%W>=X)+2*((z/W-oy+W)%W>=Y);
    }
    double chance(int z,int t)const{int q=region[z];return rate[q][t>=change[q]][kind[z]];}
};
enum Part{None,Fixed,True,Learned,LearnedOrNone,Near,Legacy9};
struct Arm{bool shared;Part part;double fade=.94,others=1,reach=1;bool legacy=false;double prior=2;};
double straight=.04;
unsigned char zone16[CAND][N],zone9[9][N]; double near_[64][64];
constexpr int cut[9][2]={{32,32},{24,24},{24,32},{24,40},{32,24},{32,40},{40,24},{40,32},{40,40}};
struct Memory{
    vector<double> n,y; double error[CAND]{}; int best=0,cands,zones; const Arm* arm; const World* w;
    void init(const Arm& a,const World& ww){arm=&a;w=&ww;cands=a.part==Learned?16:a.part==LearnedOrNone?17:a.part==Legacy9?9:1;zones=a.part==None?1:a.part==Near?64:4;
        n.assign(cands*zones*4,0);y=n;fill_n(error,CAND,0.);best=a.part==LearnedOrNone?16:0;}
    int where(int c,int z)const{switch(arm->part){case None:return 0;case Fixed:return zone16[0][z];case True:return w->region[z];case Near:return z/W/8*8+z%W/8;case Legacy9:return zone9[c][z];default:return zone16[c][z];}}
    double at(int c,int z,int k)const{ if(arm->part==Near){double a=0,b=0;const double* q=near_[where(0,z)];for(int i=0;i<64;i++){a+=q[i]*y[4*i+k];b+=q[i]*n[4*i+k];}return (a+arm->prior/4)/(b+arm->prior);}
        int i=4*(c*zones+where(c,z))+k;return (y[i]+arm->prior/4)/(n[i]+arm->prior);}
    double score(int z,int k)const{return at(best,z,k);}
    void age(){for(auto& v:n)v*=arm->fade;for(auto& v:y)v*=arm->fade;if(cands>1)for(int c=0;c<cands;c++)error[c]*=.99;}
    void add(int z,int k,int hit,double g){
        if(cands>1&&!arm->legacy){int b=arm->part==LearnedOrNone?16:0;for(int c=0;c<cands;c++){double d=at(c,z,k)-hit;error[c]+=g*d*d;}for(int c=0;c<cands;c++)if(error[c]<error[b])b=c;best=b;}
        else if(cands>1){best=0;for(int c=0;c<cands;c++){double d=at(c,z,k)-hit;error[c]+=d*d;if(error[c]<error[best])best=c;}}
        for(int c=0;c<cands;c++){int i=4*(c*zones+where(c,z))+k;n[i]+=g;y[i]+=g*hit;} }
};
struct Result{int finds=0,unique=0,sent=0,lost=0,best=0;double worth=0;U hash=14695981039346656037ULL;void log(int z,int h){hash=(hash^U(2*(z+1)+h))*1099511628211ULL;}};
struct Walker{int pos=0,dir=-1;bitset<N> own,known;Memory m;};
Result play(const World& w,int loss,const Arm& arm){
    static Walker a[A]; Memory hub; hub.init(arm,w); Result r; bitset<N> visited;
    for(int i=0;i<A;i++){a[i].pos=w.starts[i];a[i].dir=-1;a[i].own.reset();a[i].known.reset();if(!arm.legacy)a[i].m.init(arm,w);}
    for(int t=0;t<T;t++){
        array<int,A> move{},hit{},news{},heard{};
        if(arm.legacy)hub.age();
        for(int i=0;i<A;i++){
            Walker& b=a[i];const Draw& d=w.draw[t][i];const Memory& m=arm.legacy?hub:b.m; if(!arm.legacy)b.m.age();
            int o[4],c=0;for(int j=0;j<4;j++){int z=nb[b.pos][j];if(w.kind[z]>=0&&!b.own[z])o[c++]=j;}
            if(!c)for(int j=0;j<4;j++)if(w.kind[nb[b.pos][j]]>=0)o[c++]=j;
            if(!c){move[i]=-1;continue;}
            if(c==1||d.explore<.08){move[i]=o[int(d.tie*c)];continue;}
            int ties[4],q=0;double top=-1;
            for(int e=0;e<c;e++){int j=o[e],z=nb[b.pos][j];double s=m.score(z,w.kind[z])+1.*(!b.known[z])+straight*(j==b.dir);
                if(s>top+1e-12){top=s;q=0;} if(abs(s-top)<=1e-12)ties[q++]=j;}
            move[i]=ties[int(d.tie*q)];
        }
        for(int i=0;i<A;i++){
            Walker& b=a[i];int j=move[i];if(j>=0)b.pos=nb[b.pos][j];b.dir=j;int z=b.pos;bool first=!visited[z];visited.set(z);
            double p=w.chance(z,t);hit[i]=first&&w.lottery[z]<p;if(first)r.worth+=p;r.finds+=hit[i];r.log(z,hit[i]);
            news[i]=arm.legacy?first:!b.known[z];b.own.set(z);b.known.set(z);
        }
        for(int i=0;i<A;i++)if(news[i]){++r.sent;if(w.draw[t][i].link<loss/100.)++r.lost;else heard[i]=1;}
        if(arm.legacy){for(int i=0;i<A;i++)if(heard[i]){int z=a[i].pos;hub.add(z,w.kind[z],hit[i],1);for(auto& b:a)b.known.set(z);}}
        else for(int j=0;j<A;j++){Walker& b=a[j];
            if(news[j])b.m.add(b.pos,w.kind[b.pos],hit[j],1);
            for(int i=0;i<A;i++)if(i!=j&&heard[i]&&!b.known[a[i].pos]){int z=a[i].pos;b.known.set(z);if(arm.shared)b.m.add(z,w.kind[z],hit[i],arm.others);}}
    }
    r.unique=int(visited.count());r.best=arm.legacy?hub.best:a[0].m.best;return r;
}
void init(){for(int z=0;z<N;z++){nb[z][0]=z/W*W+(z+1)%W;nb[z][1]=z/W*W+(z+W-1)%W;nb[z][2]=(z+W)%N;nb[z][3]=(z+N-W)%N;
    for(int c=0;c<16;c++)zone16[c][z]=((z%W-8*(c%4)+W)%W>=32)+2*((z/W-8*(c/4)+W)%W>=32);zone16[16][z]=0;for(int c=0;c<9;c++)zone9[c][z]=(z%W>=cut[c][0])+2*(z/W>=cut[c][1]);}}
void reach(double L){for(int a=0;a<64;a++)for(int b=0;b<64;b++){auto g=[](int u){u=abs(u);return min(u,8-u);};double d=hypot(g(a%8-b%8),g(a/8-b/8));near_[a][b]=exp(-d/L);}}
