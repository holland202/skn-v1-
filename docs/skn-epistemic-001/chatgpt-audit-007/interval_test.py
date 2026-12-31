import sys,ast,math,numpy as np,itertools
src=open(sys.argv[1]).read()
exec(ast.get_source_segment(src,next(f for f in ast.parse(src).body if getattr(f,'name','')=='betting')))
alpha=.01/6
def crossing(xs,m,sign):
    s=.5
    v=.25
    w=1.
    for t,x in enumerate(xs,1):
        stake=min(math.sqrt(2*math.log(2/alpha)*t/(len(xs)*v)),.75/(m if sign==1 else 1-m))
        w*=1+sign*stake*(x-m)
        if w>=2/alpha:return True
        s+=x
        v+=(x-s/(t+1))**2
    return False
for x in [np.zeros(2000),np.ones(2000),np.full(2000,.5),np.tile([0.,1.],1000),np.repeat([0.,1.],1000),np.repeat([1.,0.],1000)]:
    lo,hi=betting(x,alpha)
    grid=np.arange(1,100)/100
    accepted=[m for m in grid if not any(crossing(x,m,d) for d in (1,-1))]
    assert all(lo<=m<=hi for m in accepted)
    print(x[0],x[-1],lo,hi,'accepted grid points',len(accepted),'reject sample mean sides', [crossing(x,.5,d) for d in (1,-1)])
for x in [np.array([np.nan,.5]),np.array([-1.,2.])]:
    print('bad input',x,betting(x,alpha))
