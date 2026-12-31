import statistics as st
from collections import defaultdict
D=defaultdict(dict)
for p in range(4):
    for l in open(f'h{p}.txt'):
        x=l.split(); D[x[0],int(x[1]),x[2]][int(x[3])]=float(x[4])
N=sorted({k[2] for k in D}); m={k:st.mean(v.values()) for k,v in D.items()}
def cmp(w,l,a,b,l2=None):
    S=sorted(D[w,l,a]); d=[D[w,l,a][s]-D[w,l if l2 is None else l2,b][s] for s in S]; h=2.9*st.stdev(d)/len(d)**.5; return '%+.1f [%+.1f, %+.1f]'%(st.mean(d),st.mean(d)-h,st.mean(d)+h)
B={}
for s in 'IS':
    for f in ('none','fixed','learned','maybe','near','true'):
        r=sorted(((sum(m['B',l,n] for l in (0,30,60,90))/4,n) for n in N if n.startswith(s+'/'+f)),reverse=True)
        B[s,f]=r[0][1]; print(s,f,' '.join('%s %.1f'%(n.split('/',2)[2],v) for v,n in r[:16]))
i=B['I','near']; 
for w in 'BAC':
    print(w,'means',{k[0]+k[1]:round(m[w,30,v],1) for k,v in B.items()})
    for l in (0,30,60,90):
        print(w,l,'| near',cmp(w,l,B['S','near'],i),'| none',cmp(w,l,B['S','none'],i),'| fixed',cmp(w,l,B['S','fixed'],i),'| learned',cmp(w,l,B['S','learned'],i),'| maybe',cmp(w,l,B['S','maybe'],i),'| true',cmp(w,l,B['S','true'],i),'| own plain-near',cmp(w,l,B['I','none'],i),'| visits',cmp(w,l,i,i,100))
d=[D['B',30,B['S','near']][s]-D['B',30,i][s] for s in D['B',30,i]];print('sd',st.stdev(d))
