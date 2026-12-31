#include "swarm7.cpp"
int main(){init();reach(1);
 struct S{string n;Arm a;};vector<S> v;auto add=[&](string n,bool sh,Part p,bool leg,double pr){Arm a{sh,p};a.legacy=leg;a.prior=pr;v.push_back({n,a});};
 add("G2",1,None,1,2);add("F2",1,Fixed,1,2);add("L2",1,Legacy9,1,2);add("O2",1,True,1,2);add("G16",1,None,1,16);add("F16",1,Fixed,1,16);add("L16",1,Legacy9,1,16);add("O16",1,True,1,16);
 add("Fkeep2",1,Fixed,0,2);add("Gkeep2",1,None,0,2);add("Fkeep16",1,Fixed,0,16);add("own2",0,None,0,2);add("own16",0,None,0,16);
 for(char ty:{'A','B'})for(int s=72600000;s<72600256;s++){World w(s,ty);for(int l:{0,30,60,90})for(auto&x:v)cout<<ty<<' '<<l<<' '<<x.n<<' '<<s<<' '<<play(w,l,x.a).finds<<'\n';}}
