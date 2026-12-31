import statistics as st
from collections import defaultdict
D=defaultdict(dict)
for p in range(4):
    for l in open(f'g{p}.txt'):
        x=l.split(); D[x[0],int(x[1]),x[2]][int(x[3])]=float(x[4])
N=sorted({k[2] for k in D}); m={k:st.mean(v.values()) for k,v in D.items()}
for w in 'BAC':
    print("world",w,"mean over 0,30,60,90% loss")
    for s in 'IS':
        r=sorted(((sum(m[w,l,n] for l in (0,30,60,90))/4,n) for n in N if n[0]==s),reverse=True)
        print('  ',s,' '.join('%s %.1f'%(n[2:],v) for v,n in r[:9]),'| none by fading',' '.join('%.1f'%(sum(m[w,l,'%s/f%d/none'%(s,f)] for l in (0,30,60,90))/4) for f in (88,91,94,97,99)))
def cmp(w,l,a,b):
    S=sorted(D[w,l,a]); d=[D[w,l,a][s]-D[w,l,b][s] for s in S]; h=2.9*st.stdev(d)/len(d)**.5; return '%+.1f [%+.1f, %+.1f]'%(st.mean(d),st.mean(d)-h,st.mean(d)+h)
import sys
best={}
for s in 'IS': best[s]=max((sum(m['B',l,n] for l in (0,30,60,90))/4,n) for n in N if n[0]==s and not n.endswith('true'))[1]
T=max((sum(m['B',l,n] for l in (0,30,60,90))/4,n) for n in N if n[0]=='S' and n.endswith('true'))[1]
print(best,T)
for w in 'ABC':
    for l in (0,30,60,90,100): print(w,l,'best shared - best own',cmp(w,l,best['S'],best['I']),'| told borders - best shared',cmp(w,l,T,best['S']))
