"""Reproduce the Neural 003 frozen table. No network access.
Usage: python make_table.py /path/to/model.safetensors
Inference adapted verbatim from the load and cache functions of
holland202/skn-v1- 81e10de86d6971424b2c7f5dbd09f335eb691c84, examples/neural-003/run.py.
"""
import sys
import numpy as np
import hashlib,json,itertools
from pathlib import Path
from scipy.special import softmax,erf
def load():
 b=Path(sys.argv[1]).read_bytes()
 assert hashlib.sha256(b).hexdigest()=='e14dc28706e3d65e005af322c959aecd6a5d2bae7d5717ca3e484e7f4d86b55a'
 h=int.from_bytes(b[:8],'little')
 return {k:np.frombuffer(b,'<f',count=np.prod(m['shape']),offset=8+h+m['data_offsets'][0]).reshape(m['shape']).copy() for k,m in json.loads(b[8:h+8]).items() if k!='__metadata__'}
def cache(W):
 def ln(x,k):
  return (x-x.mean(-1,keepdims=True))/np.sqrt(x.var(-1,keepdims=True)+1e-5)*W[k+'.weight']+W[k+'.bias']
 a=np.arange(6,dtype='f')[:,None]/(10000**(np.arange(0,30,2,dtype='f')/30))
 def rope(x):
  c,s=np.cos(a),np.sin(a);p,q=x[...,::2],x[...,1::2]
  return np.stack([p*c-q*s,p*s+q*c],-1).reshape(x.shape)
 ids=list(itertools.product(*([[16,17]]*4),range(33,37),[16,17]))
 x=W['emb.weight'][np.array(ids)]
 for l in range(5):
  p=f'blocks.{l}.'
  q,k,v=(ln(x,p+'ln1')@W[p+'qkv.weight'].T).reshape(128,6,3,4,30).transpose(2,0,3,1,4)
  att=rope(q)@rope(k).swapaxes(-1,-2)/np.float32(30**.5)
  att[:,:,*np.triu_indices(6,1)]=-np.inf
  x+=(softmax(att,axis=-1)@v).transpose(0,2,1,3).reshape(x.shape)@W[p+'o.weight'].T
  y=ln(x,p+'ln2')@W[p+'up.weight'].T
  x+=(.5*y*(1+erf(y/np.float32(2**.5))))@W[p+'down.weight'].T
 return softmax(ln(x[:,-1],'lnf')@W['emb.weight'][33:37].T,axis=1)

if __name__ == '__main__':
 if not __debug__: raise RuntimeError("Run without -O for checksum check")
 w=load()
 assert sum(x.size for x in w.values()) == 989520
 a=cache(w)
 assert a.shape==(128,4) and np.isfinite(a).all() and np.all(a>=0)
 assert np.allclose(a.sum(axis=1),1) and np.ptp(a,axis=0).max() > 1e-4
 np.savetxt("table.txt",a,fmt="%.10g")
 print("parameters",sum(x.size for x in w.values()),"table",a.shape,"unique rows",len(np.unique(a,axis=0)))
 print("table SHA256",hashlib.sha256(Path("table.txt").read_bytes()).hexdigest())

