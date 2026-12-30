int X,Y,shape,policy;
int zone(int z,int x,int y){
    return (z%W>=x)+2*(z/W>=y);
}
int region(int z){
    int wave=shape?int(round(8*sin(2*acos(-1.)*(z/W)/64))):0;
    return zone(z,X+wave,Y);
}
constexpr int cut[9][2]={{32,32},{24,24},{24,32},{24,40},{32,24},{32,40},{40,24},{40,32},{40,40}};
struct HubMemory {
    Counts c[9][4];
    double error[9]{};
    int best=0;
    int count()const{return policy>=3?9:1;}
    int index(int i,int z)const{
        if(policy==0)return 0;
        if(policy==2)return region(z);
        return zone(z,cut[i][0],cut[i][1]);
    }
    void age(){
        for(int i=0;i<count();i++){
            for(auto& b:c[i])b.age();
            error[i]*=.99;
        }
    }
    double score(int z,int k)const{
        if(policy!=4)return c[best][index(best,z)].estimate(k);
        double sum=0;
        for(int i=0;i<9;i++)sum+=c[i][index(i,z)].estimate(k);
        return sum/9;
    }
    void accept(int z,int k,int hit){
        best=0;
        for(int i=0;i<count();i++){
            auto& b=c[i][index(i,z)];
            double d=b.estimate(k)-hit;
            error[i]+=d*d;
            b.add(k,hit);
            if(policy==3 && error[i]<error[best])best=i;
        }
    }
} memory6;
