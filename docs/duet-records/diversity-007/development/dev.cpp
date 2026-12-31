#include "swarm7.cpp"
// args: reach straight | prints world loss arm seed finds worth unique sent best
int main(int c,char** v){init();int part=atoi(v[1]),parts=atoi(v[2]);string set=v[3];
 struct Named{string name;Arm a;double L;double st;};vector<Named> S;
 auto add=[&](string n,bool sh,Part p,double f=.94,double o=1,double L=1,double st=.04){Arm a{sh,p,f,o};S.push_back({n,a,L,st});};
 if(set=="base"){add("I0",0,None);add("I4",0,Fixed);add("IL",0,Learned);add("IT",0,True);add("S0",1,None);add("S4",1,Fixed);add("SL",1,Learned);add("ST",1,True);add("SM",1,LearnedOrNone);add("SN.5",1,Near,.94,1,.5);add("SN1",1,Near,.94,1,1);add("SN2",1,Near,.94,1,2);add("S0w25",1,None,.94,.25);add("S0w50",1,None,.94,.5);}
 if(set=="grid")for(int sh:{0,1})for(double f:{.88,.91,.94,.97,.99}){string t=string(sh?"S":"I")+"/f"+to_string(int(f*100+.5))+"/";add(t+"none",sh,None,f);add(t+"fixed",sh,Fixed,f);add(t+"learned",sh,Learned,f);add(t+"near.5",sh,Near,f,1,.5);add(t+"near1",sh,Near,f,1,1);add(t+"near2",sh,Near,f,1,2);add(t+"near3",sh,Near,f,1,3);add(t+"true",sh,True,f);}
 if(set=="r3"){for(double p:{1.,2.,4.}){for(double L:{2.,3.,4.,6.}){add("I/r"+to_string(int(L))+"/p"+to_string(int(p)),0,Near,.94,1,L);S.back().a.prior=p;}for(double L:{1.,2.})for(double o:{.5,1.}){add("S/r"+to_string(int(L))+"/w"+(o<1?".5":"1")+"/p"+to_string(int(p)),1,Near,.94,o,L);S.back().a.prior=p;}}}
 if(set=="r4")for(double p:{2.,4.,8.,16.}){string q="/p"+to_string(int(p));for(double L:{1.,2.,3.,6.}){add("I/near/r"+to_string(int(L))+q,0,Near,.94,1,L);S.back().a.prior=p;}
  for(double L:{1.,2.})for(double o:{.5,1.}){add("S/near/r"+to_string(int(L))+(o<1?"w.5":"w1")+q,1,Near,.94,o,L);S.back().a.prior=p;}
  for(int sh:{0,1})for(auto [n,pt]:vector<pair<string,Part>>{{"none",None},{"fixed",Fixed},{"learned",Learned},{"maybe",LearnedOrNone},{"true",True}}){add(string(sh?"S/":"I/")+n+q,sh,pt);S.back().a.prior=p;}}
 if(set=="r5")for(double p:{16.,32.,64.}){string q="/p"+to_string(int(p));auto g=[&](string n,bool sh,Part pt,double o,double L){add(n+q,sh,pt,.94,o,L);S.back().a.prior=p;};g("I/none",0,None,1,1);g("I/near",0,Near,1,3);g("S/learned",1,Learned,1,1);g("S/near",1,Near,.5,2);}
 vector<int> seeds;for(int s=72600000;s<72600256;s++)seeds.push_back(s);for(int s=72500000;s<72500512;s++)seeds.push_back(s);
 for(char ty:{'A','B','C'})for(size_t q=part;q<seeds.size();q+=parts){World w(seeds[q],ty);for(int l:{0,30,60,90,100})for(auto& n:S){reach(n.L);straight=n.st;auto r=play(w,l,n.a);cout<<ty<<' '<<l<<' '<<n.name<<' '<<seeds[q]<<' '<<r.finds<<' '<<r.worth<<' '<<r.unique<<' '<<r.sent<<' '<<r.best<<'\n';}}}
