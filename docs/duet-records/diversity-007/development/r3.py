import statistics as st
from collections import defaultdict
D=defaultdict(dict)
for p in range(4):
    for l in open(f'r{p}.txt'):
        x=l.split(); D[x[0],int(x[1]),x[2]][int(x[3])]=float(x[4])
N=sorted({k[2] for k in D}); m={k:st.mean(v.values()) for k,v in D.items()}
def cmp(w,l,a,b):
    S=sorted(D[w,l,a]); d=[D[w,l,a][s]-D[w,l,b][s] for s in S]; h=2.9*st.stdev(d)/len(d)**.5; return '%+.1f [%+.1f, %+.1f]'%(st.mean(d),st.mean(d)-h,st.mean(d)+h)
for w in 'BC':
    for s in 'IS': print(w,' '.join('%s %.1f'%(n[2:],v) for v,n in sorted(((sum(m[w,l,n] for l in (0,30,60,90))/4,n) for n in N if n[0]==s),reverse=True)))
b={s:max((sum(m['B',l,n] for l in (0,30,60,90))/4,n) for n in N if n[0]==s)[1] for s in 'IS'}; print(b)
for w in 'BC':
    for l in (0,30,60,90): print(w,l,'tuned',cmp(w,l,b['S'],b['I']),'| simple r1 against r3',cmp(w,l,'S/r1/w1/p2','I/r3/p2'))
