from statistics import mean, stdev
import csv

data = {}
for i in range(4):
    with open(f'raw{i}.csv') as src:
        rows = csv.reader(src)
        next(rows)
        for row in rows:
            s,h,g,a,f,second,u,p,e = map(int,row[:-1])
            assert (s,h,g,a) not in data
            assert 0<=second<=f<=u<=1280 and 0<=p<=e<=112
            data[s,h,g,a] = f,second,u,p,e
assert len(data)==31232
seeds = range(72500000,72500512)
print('world gpt arm finds second unique persistent_count eligible_count')
for h in range(4):
    for g in range(2):
        for a in range(12 if h==2 and not g else 7):
            rows = [data[s,h,g,a] for s in seeds]
            print(h,g,a,*('%.4f'%mean(x) for x in zip(*rows)))

def contrasts(s):
    def f(a,h=2,g=0):
        return data[s,h,g,a][0]
    x = f(3)
    d = x-f(0)
    b = f(10)
    return [d,x-f(1),x-f(2),x-f(4),x-f(5),x-f(6),
            f(3,3)-f(0,3),f(3,1)-f(0,1),f(3,2,1)-f(0,2,1),f(3,2,1)-x,
            d-f(3,0)+f(0,0),b-f(7),b-f(9),b-f(8),b-f(9)-f(8)+f(7),
            (data[s,2,0,10][3]-data[s,2,0,7][3])/112,b-f(11),b-x,b-f(0)]

print('id mean low high half1 half2 positive zero negative threshold verdict')
labels = ['P'+str(i) for i in range(1,12)]+list('ABCDEFGH')
for label,v in zip(labels,zip(*(contrasts(s) for s in seeds)),strict=True):
    m = mean(v)
    w = 2.9*stdev(v)/len(v)**.5
    threshold = 5 if label=='P1' else 0
    verdict = 'supported' if m-w>threshold else 'refuted' if m+w<threshold else 'unresolved'
    print(label,*('%.5f'%x for x in [m,m-w,m+w,mean(v[:256]),mean(v[256:])]),
          sum(x>0 for x in v),v.count(0),sum(x<0 for x in v),threshold,verdict)
