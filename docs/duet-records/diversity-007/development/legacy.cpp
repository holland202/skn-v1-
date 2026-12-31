#include "swarm7.cpp"
int main(){init();for(int s=72600000;s<72600256;s++){World w(s,'A');for(int l:{0,30,60,90})for(int p:{0,1,2,3}){Arm a{true,p==0?None:p==1?Fixed:p==2?True:Legacy9};a.legacy=true;auto r=play(w,l,a);
 cout<<s<<",0,"<<l<<','<<"GFOL"[p]<<','<<r.finds<<','<<r.unique<<','<<r.sent<<','<<r.lost<<','<<hex<<r.hash<<dec<<'\n';}}}
