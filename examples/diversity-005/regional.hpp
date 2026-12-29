// Included after the original Counts definition. Single-threaded missions.
using Rates=array<double,4>;
int region(int z){return (z%W>=32)+2*(z/W>=32);}
struct Schedule {
    Rates rates[4][5];
    int times[4][4];
    double label[T][A];
    Eight order{};
    void build(const World& w){
        Rng r{mt19937_64(w.seed+2000000000ULL)};
        for(int q=0;q<4;q++){
            auto draw=[&](int n){rates[q][n]=w.rates;r.mix(rates[q][n]);};
            draw(0);
            times[q][0]=40+r.pick(81);draw(1);
            for(int j=0;j<3;j++){
                times[q][j+1]=20+45*j+r.pick(31);draw(j+2);
            }
        }
        Rng l{mt19937_64(w.seed+3000000000ULL)};
        for(int i=0;i<A;i++)order[i]=i;
        l.mix(order);
        for(auto& row:label)for(auto& x:row)x=l.unit();
    }
    int reward(const World& w,int z,int h,int t) const {
        if(!h)return w.reward(z,t>=80);
        int q=region(z),n=0;
        if(h==2)n=t>=times[q][0];
        if(h==3)for(int j=1;j<=3;j++)if(t>=times[q][j])n=j+1;
        return w.lottery[z]<rates[q][n][w.kind[z]];
    }
} env5;

Rates hypotheses[24];
void prepare(){
    Rates p{.02,.10,.25,.55};
    int n=0;
    do{hypotheses[n++]=p;}while(next_permutation(p.begin(),p.end()));
    assert(n==24);
}
struct Belief {
    array<double,24> weight;
    int updates=0;
    Belief(){weight.fill(1./24);}
    void age(){for(double& v:weight)v=.985*v+.015/24;}
    void add(int k,int hit){
        ++updates;
        double sum=0;
        for(int n=0;n<24;n++){
            double p=hypotheses[n][k];
            weight[n]*=hit?p:1-p;
            sum+=weight[n];
        }
        assert(sum>0);
        for(double& v:weight)v/=sum;
    }
    double estimate(int k)const{
        double p=0;
        for(int n=0;n<24;n++)p+=weight[n]*hypotheses[n][k];
        return p;
    }
    int top()const{
        int b=0;
        for(int k=1;k<4;k++)if(estimate(k)>estimate(b)+1e-12)b=k;
        return b;
    }
};
int arm;
struct Shared {
    Counts counts[4];
    Belief pool[4];
    int peers[4]{};
    void age(){
        if(arm==1)for(auto& c:counts)c.age();
        if(arm==4)for(auto& b:pool)b.age();
        fill_n(peers,4,0);
    }
} hub;
struct Memory {
    Counts counts[4];
    Belief belief[4];
    int earlier[4]{}, previous=-1;
    bool privateModel()const{return arm==3 || arm==5 || arm>=7;}
    void age(){
        if(arm==2)for(auto& c:counts)c.age();
        if(privateModel())for(auto& b:belief)b.age();
    }
    double score(int z,int k,const Counts& recent)const{
        int q=region(z);
        if(arm==0)return recent.estimate(k);
        if(arm==1)return hub.counts[q].estimate(k);
        if(arm==2)return counts[q].estimate(k);
        if(arm==4)return hub.pool[q].estimate(k);
        if(arm==6)return .23;
        double p=belief[q].estimate(k);
        if((arm==8 || arm==10 || arm==11) && previous>=0){
            int same=hub.peers[k]-(previous==k);
            assert(same>=0 && same<=7);
            p+=.12*(7-same)/7.;
        }
        return p;
    }
    void observe(int z,int k,int hit,int i,int t){
        int q=region(z);
        if(arm==1)hub.counts[q].add(k,hit);
        if(arm==2)counts[q].add(k,hit);
        if(arm==4)hub.pool[q].add(k,hit);
        if(!privateModel())return;
        double chance=arm<7?1.:arm<9?.75:env5.order[i]<4?1.:.5;
        if(env5.label[t][i]<chance)
            belief[q].add((k+(arm==5 || arm==11))%4,hit);
    }
};
