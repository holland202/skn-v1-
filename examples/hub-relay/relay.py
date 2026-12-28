import random,csv,statistics as st
from collections import deque
adj=[[(z//100+dy)%100*100+(z%100+dx)%100 for dx,dy in ((1,0),(-1,0),(0,1),(0,-1))] for z in range(10000)]
def world(seed,stable):
 r=random.Random(seed); rates=[.55,.25,.1,.02];r.shuffle(rates)
 maps=[]
 for m in range(4):
  if m==2 and not stable:rates.reverse()
  cue=[r.randrange(4) if r.random()>.08 else -1 for _ in adj]
  food={i for i,k in enumerate(cue) if k>=0 and r.random()<rates[k]}
  starts=r.sample([z for z,k in enumerate(cue) if k>=0],8)
  maps.append((cue,food,starts))
 return maps
class Memory:
 def __init__(self):
  self.n=[0]*4; self.y=[0]*4; self.q=deque()
 def add(self,t,k,y):
  self.n[k]+=1;self.y[k]+=y;self.q.append((t,k,y))
 def expire(self,t):
  while self.q and self.q[0][0]<=t-24:
   _,k,y=self.q.popleft();self.n[k]-=1;self.y[k]-=y
 def copy(self):
  b=Memory();b.n=self.n[:];b.y=self.y[:];b.q=self.q.copy();return b
def choose(z,seen,mem,cue,u,mode):
 opts=[w for w in adj[z] if cue[w]>=0]
 if not opts:return z
 fresh=[w for w in opts if w not in seen]
 opts=fresh or opts
 if mode!='A' and u>=.15:
  p=8 if mode=='F' else 2
  def score(w):
   k=cue[w];return (mem.y[k]+.25*p)/(mem.n[k]+p)
  best=max(map(score,opts));opts=[w for w in opts if score(w)==best]
  u=(u-.15)/.85
 return opts[min(len(opts)-1,int(u*len(opts)))]
def shadow(z,mem,cue,food,seed,mode):
 r=random.Random(seed+500000);seen=set();wins=0
 for t in range(120,140):
  if mode=='F':mem.expire(t)
  z=choose(z,seen,mem,cue,r.random(),mode)
  if z not in seen:
   y=int(z in food);wins+=y;mem.add(t,cue[z],y);seen.add(z)
 return wins
def run(seed,maps,policy):
 mode="E"; archive=[]
 r=random.Random(seed+90000);hub=Memory();local=[Memory() for _ in range(8)]
 names=[];scores=[0]*4;out=msg=0
 for t in range(320):
  m=t//80
  if t%80==0:
   if policy in ('empty','full','gate'):
    if t: archive.append(tuple(hub.q))
    prior=hub;accepted=False
    hub=Memory();local=[Memory() for _ in range(8)]
    assert not hub.q and not any(x.q for x in local)
   cue,original,starts=maps[m];food=original.copy();pos=starts[:];seen=[set() for _ in pos]
  if policy=='rolling':
   for b in local+[hub]:b.expire(t)
  if t==120:
   warm=shadow(pos[0],hub.copy(),cue,food,seed,mode)
   cold=shadow(pos[0],Memory(),cue,food,seed,mode)
   seen[0]=set();local[0]=Memory()
  down=280<=t<320
  online=mode in 'DEFG' and not down and (mode!='G' or t%4==0)
  ring=mode=='C' or (down and mode in 'EFG')
  if online:
   brief=hub.copy()
   if m and t%80==8 and policy=='gate':
    def top(b):return max(range(4),key=lambda k:(b.y[k]+.5)/(b.n[k]+2))
    accepted=top(hub)==top(prior)
   if m and (policy=='full' or accepted):
    for k in range(4):
     brief.n[k]+=prior.n[k];brief.y[k]+=prior.y[k]
   local=[brief.copy() for _ in pos];msg+=8
  events=[]
  for i,z in enumerate(pos):
   w=choose(z,seen[i],local[i],cue,r.random(),mode);pos[i]=w
   if t==0 or (t==120 and i==0):
    names.append(['Flint','Reed','Dune','Frost'][cue[w]]+['step','drift','trail','glide'][adj[z].index(w) if w!=z else 0]+'-'+str(i+1 if t==0 else 9))
   if w in seen[i]:continue
   seen[i].add(w);y=int(w in food);food.discard(w)
   scores[m]+=y;out+=y*down;events.append((i,cue[w],y))
  if online:msg+=8
  for i,k,y in events:
   local[i].add(t,k,y)
   if mode in 'DEFG':hub.add(t,k,y)
   if ring:
    for j in ((i-1)%8,(i+1)%8):local[j].add(t,k,y);msg+=1
  # Hub above represents pooled pending logs; inaccessible until sync.
 if policy in ('empty','full','gate'):
  archive.append(tuple(hub.q))
  for j,log in enumerate(archive):
   assert all(t//80==j for t,k,y in log)
   assert sum(y for t,k,y in log)==scores[j]
 assert sum(scores)<=sum(len(f) for _,f,_ in maps)
 return [*scores,sum(scores),out,warm,cold,msg,sum(scores)-.01*msg,' '.join(names)]
with open('raw.csv','w') as f:
 w=csv.writer(f);w.writerow('stable seed policy m1 m2 m3 m4 total'.split())
 for stable in (False,True):
  d={p:[] for p in ('empty','full','gate')}
  for seed in range(45000,45064):
   maps=world(seed,stable)
   for p in d:
    row=run(seed,maps,p)[:5];d[p].append(row);w.writerow([stable,seed,p,*row])
   assert len({d[p][-1][0] for p in d})==1
  for p in d:print(stable,p,*[round(st.mean(v),2) for v in zip(*d[p])])
  for a,b,i in [('full','empty',4),('gate','full',2),('gate','empty',4)]:
   v=[x[i]-y[i] for x,y in zip(d[a],d[b])]
   print(a,b,i,st.mean(v),'+/-',round(1.96*st.stdev(v)/8,2))
