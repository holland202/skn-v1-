"""DEV candidate for a predeclared horizon. Returns None for an empty intersection."""
import numpy as np
import math
def bounds(x, *, horizon, alpha=.01/6, cap=.75):
    x=np.asarray(x,dtype=float)
    if (x.ndim!=1 or type(horizon)!=int or horizon<1 or len(x)!=horizon
        or not np.isfinite(x).all() or np.any((x<0)|(x>1))
        or not 0<alpha<1 or not 0<cap<1):
        raise ValueError('invalid observations or design')
    goal=math.log(2)-math.log(alpha)
    t=np.arange(1,horizon+1)
    means=(.5+x.cumsum())/(1+t)
    variances=(.25+np.cumsum((x-means)**2))/(1+t)
    stakes=np.sqrt(2*goal/(horizon*np.r_[.25,variances[:-1]]))
    def reject(m,sign):
        den=m if sign==1 else 1-m
        bet=stakes if den==0 else np.minimum(stakes,cap/den)
        return np.max(np.log1p(sign*bet*(x-m)).cumsum())>=goal
    def edge(sign):
        a,b=(0.,1.) if sign==1 else (1.,0.)
        if not reject(a,sign): return a
        for _ in range(52):
            m=(a+b)/2
            if reject(m,sign): a=m
            else: b=m
        return a
    low,high=edge(1),edge(-1)
    return None if low>high else (low,high)
