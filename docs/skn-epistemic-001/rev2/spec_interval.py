"""The interval once more, in plain Python, from the words of the plan (section 7). Compared with interval2.py on made-up numbers."""
import math, random, sys
from interval2 import interval
def text(d, a):
    x=[(v+1)/2 for v in d]; n=len(x); L=math.log(2/a); s=0.; q=0.; v=.25; stake=[]
    for t,xt in enumerate(x,1):
        stake.append(math.sqrt(2*L/(n*v))); s+=xt; mean=(.5+s)/(t+1); q+=(xt-mean)**2; v=(.25+q)/(t+1)
    def low(m):
        w=0
        for k,xt in zip(stake,x):
            w+=math.log(1+(min(k,.9/m) if m>0 else k)*(xt-m))
            if w>=L: return True
        return False
    def high(m):
        w=0
        for k,xt in zip(stake,x):
            w+=math.log(1-(min(k,.9/(1-m)) if m<1 else k)*(xt-m))
            if w>=L: return True
        return False
    lo,up=0.,1.
    if low(0.):
        out,ins=0.,1.
        for _ in range(52):
            m=(out+ins)/2
            if low(m): out=m
            else: ins=m
        lo=out
    if high(1.):
        out,ins=1.,0.
        for _ in range(52):
            m=(out+ins)/2
            if high(m): out=m
            else: ins=m
        up=out
    return None if lo>up else (2*lo-1,2*up-1)
r=random.Random(3); worst=0; none=0; k=0
for n,kind in [(50,0),(200,1),(400,2),(400,3),(30,4),(300,5)]*3:
    f={0:lambda:r.uniform(-1,1),1:lambda:max(-1,min(1,r.gauss(.02,.03))),2:lambda:r.choice((-1,1)),3:lambda:0.0,4:lambda:1.0,5:lambda:(r.random()<.03)*r.uniform(-1,1)}[kind]
    d=[f() for _ in range(n)]; a=.01/14; p,q=interval(d,worlds=n,alpha=a),text(d,a); k+=1
    assert (p is None)==(q is None); 
    if p: worst=max(worst,abs(p[0]-q[0]),abs(p[1]-q[1]))
print(k,'cases, largest difference',worst)
