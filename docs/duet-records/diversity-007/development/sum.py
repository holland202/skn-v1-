import sys,statistics as st
from collections import defaultdict
D=defaultdict(dict)
for f in sys.argv[2:]:
    for l in open(f):
        x=l.split(); D[x[0],int(x[1]),x[2]][int(x[3])]=float(x[4])
ref=sys.argv[1].split(',')
names=[];[names.append(k[2]) for k in D if k[2] not in names]
z=2.9
for w in 'ABC':
    for l in (0,30,60,90,100):
        if (w,l,names[0]) not in D: continue
        S=sorted(D[w,l,names[0]]); print(w,l,' '.join('%s %.1f'%(a,st.mean(D[w,l,a].values())) for a in names))
        for r in ref:
            o=[]
            for a in names:
                if a==r: continue
                d=[D[w,l,a][s]-D[w,l,r][s] for s in S]; m=st.mean(d);h=z*st.stdev(d)/len(d)**.5; o.append('%s %+.1f±%.1f%s'%(a,m,h,'*' if abs(m)>h else ''))
            print('     minus',r,' | '.join(o))
