from bounds import bounds
import numpy as np
for x in [np.zeros(2000),np.ones(2000),np.full(2000,.5),np.tile([0.,1.],1000),np.repeat([0.,1.],1000),np.repeat([1.,0.],1000)]:
    v=bounds(x,horizon=2000)
    print(x[0],x[-1],v)
    if np.count_nonzero(np.diff(x))==1:assert v is None
    else:assert v[0]<=x.mean()<=v[1]
for x in [[],[np.nan,.5],[-1,2],[.5]]:
    try:bounds(x,horizon=2)
    except ValueError:continue
    raise AssertionError()
print('invalid inputs rejected')
