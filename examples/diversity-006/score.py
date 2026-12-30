import csv
from statistics import mean,stdev
data={}
with open('raw.csv') as src:
    for r in csv.DictReader(src):
        key=int(r['seed']),int(r['shape']),int(r['loss']),r['arm']
        assert key not in data
        data[key]=[int(r[k]) for k in 'finds unique sent lost x y xhat yhat'.split()]
assert len(data)==10240
seeds=range(72600000,72600256)
print('shape loss arm finds coverage sent lost')
for h in range(2):
    for l in [0,30,60,90]:
        for a in 'GFOLM':
            rows=[data[s,h,l,a] for s in seeds]
            assert all(r[4:6]==data[s,0,0,'G'][4:6] for s,r in zip(seeds,rows))
            print(h,l,a,*[round(mean(x),4) for x in list(zip(*rows))[:4]])
        for label,i in [('learned',6),('fixed',None)]:
            rows=[data[s,h,l,'L'] for s in seeds]
            print(label,'base cut MAE',mean(abs(r[4+j]-(r[i+j] if i else 32)) for r in rows for j in [0,1]))
def delta(s):
    def f(a,l=30,h=0):return data[s,h,l,a][0]
    def d(l,h=0):return f('L',l,h)-f('G',l,h)
    return [d(30),f('L')-f('F'),f('L')-f('M'),f('O')-f('L'),d(60),d(90),
            f('L',0)-f('L'),d(30,1),f('L',30,1)-f('F',30,1),d(0)-d(60),f('F')-f('G')]
print('prediction mean low high wins ties losses threshold verdict')
for i,v in enumerate(zip(*(delta(s) for s in seeds)),1):
    m=mean(v)
    w=2.9*stdev(v)/16
    t=5 if i==1 else 0
    print('P'+str(i),*['%.5f'%x for x in [m,m-w,m+w]],sum(x>0 for x in v),v.count(0),sum(x<0 for x in v),t,
          'supported' if m-w>t else 'refuted' if m+w<t else 'unresolved')
