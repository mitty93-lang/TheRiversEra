from itertools import product
from functools import lru_cache
from random import Random
from collections import defaultdict
import json,sys,subprocess,unittest

def independent(rows,storage_options,outages,restored_floor,deadline_pairs):
    N=len(rows); Z=[(-1,0), *outages]; fronts=[]
    for pair in deadline_pairs:
        grace=max(pair)
        prices={}
        for (a,c),(b,d) in product(*storage_options):
            S=set(product(range(a+1),range(b+1)))
            def trial(start,K):
                @lru_cache(None)
                def go(t,s,cluster,count):
                    if t==N:return s==start
                    G=defaultdict(list)
                    for j in cluster:
                        u,v=Z[j];G[not u<=t<u+v].append(j)
                    da,ga,db,gb,on=rows[t]
                    for available,children in G.items():
                        C=None if count is None else min(grace,count+1)
                        # A fresh down-state sets zero elapsed healthy slots.
                        if not available:C=0
                        deadline=tuple(f if available and count is not None and C==g and count==g-1 else 0 for f,g in zip(restored_floor,pair))
                        x,y=s;n=K*available
                        V=((x+g-da-q,y+h-db+q) for g,h,q in product(range(ga+1),range(gb+1),range(-n,n+1)))
                        if not any(z in S and all(x>=y for x,y in zip(z,deadline)) and go(t+1,z,tuple(children),C) for z in V):return False
                    return True
                return go(0,start,tuple(range(len(Z))),None)
            cap=max(a,b)+max(max(r[1],r[3]) for r in rows)
            peak=next((K for K in range(cap+1) if any(trial(s,K) for s in S)),None)
            if peak is not None:
                p=c+d;prices[p]=min(peak,prices.get(p,peak))
        fronts.append([(c,p) for c,p in sorted(prices.items()) if all(x>=c or y>p for x,y in prices.items())])
    return fronts

def view(z):return [[(a["cost"],a["peak"]) for a in r["frontier"]] for r in z["results"]]
from tie_priority_recovery import solve
class T(unittest.TestCase):
    def test_independent(self):
        R=Random(135017)
        for i in range(36):
            rows=[[*(R.randrange(2) for _ in range(4)),1] for t in range(5)]
            m=[[[0,0],[1,R.randrange(1,5)]],[[0,0],[1,R.randrange(1,5)]]]
            q=dict(rows=rows,storage_options=m,outages=[[0,1],[1,1],[1,2]],restored_floor=[R.randrange(2),R.randrange(2)],deadline_pairs=[[1,1],[1,2],[2,1],[2,2]])
            self.assertEqual(view(solve(**q)),independent(**q))
        print("144 independent deadline-pair frontiers / 576 capacity-pair choices")
    def test_cli_and_generation_thresholds(self):
        z=json.loads(subprocess.check_output([sys.executable,"-I","-B","tie_priority_recovery.py","EXAMPLE.json"]))
        with open("EXAMPLE.json") as f:q=json.load(f)
        self.assertEqual(view(z),[[],[],[(7,1)],[(7,1)]])
        self.assertEqual(view(z),independent(**q))
        for A,shape in ((2,[[],[(7,1)],[(7,1)],[(7,1)]]),(3,[[(7,1)]]*4)):
            q["rows"][1][1]=A
            self.assertEqual(view(solve(**q)),shape);self.assertEqual(independent(**q),shape)
if __name__=="__main__":unittest.main()
