"""What does the 'reversal' do? Rates are shuffled over terrain types, then type k takes the rate of type 3-k."""
import itertools,random,csv
from statistics import mean,stdev
R=(.55,.25,.10,.02); from collections import Counter
print(Counter(sorted(p[::-1],reverse=False)and sorted(R,reverse=True).index(p[::-1][p.index(.55)])+1 for p in itertools.permutations(R)))
# hub-relay: cost of stale advice in mission 3, by the new rank of the old best terrain
def rank(seed):
    r=random.Random(seed); a=list(R); r.shuffle(a); return sorted(R,reverse=True).index(a[::-1][a.index(.55)])+1
rows={(r['stable'],int(r['seed']),r['policy']):r for r in csv.DictReader(open('/root/scratch/skn/hub-relay/raw.csv'))}
for k in (2,3,4):
    s=[x for x in range(45000,45064) if rank(x)==k]; v=[int(rows['False',x,'full']['m3'])-int(rows['False',x,'empty']['m3']) for x in s]
    print('hub-relay: old best becomes number',k,'in',len(s),'worlds; full minus empty, mission 3:',round(mean(v),1),'+/-',round(1.96*stdev(v)/len(v)**.5,1))
