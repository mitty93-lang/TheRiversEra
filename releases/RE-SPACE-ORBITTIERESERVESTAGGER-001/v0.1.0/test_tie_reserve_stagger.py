from itertools import product
from pathlib import Path
from functools import lru_cache
from random import Random
from collections import defaultdict
import json,sys,subprocess,unittest

def independent(rows,storage_options,outages,restored_floor,grace_options,hold_by_site):
    N=len(rows); Z=[(-1,0), *outages]; fronts=[]
    for starts in grace_options:
        grace=max(g+w for g,w in zip(starts,hold_by_site))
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
                        deadline=tuple(f if available and count is not None and g<=C<g+w else 0 for f,g,w in zip(restored_floor,starts,hold_by_site))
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
from tie_reserve_stagger import solve
class T(unittest.TestCase):
    def test_independent(self):
        R=Random(135017)
        for i in range(36):
            rows=[[*(R.randrange(2) for _ in range(4)),1] for t in range(6)]
            m=[[[0,0],[1,R.randrange(1,5)]],[[0,0],[1,R.randrange(1,5)]]]
            q=dict(rows=rows,storage_options=m,outages=[[0,1],[1,1],[0,2]],restored_floor=[R.randrange(2),R.randrange(2)],grace_options=[[1,1],[1,2],[2,1],[2,2]],hold_by_site=[2,2])
            self.assertEqual(view(solve(**q)),independent(**q))
        print("144 independent stagger frontiers / 576 capacity-pair choices")
    def test_worked_and_matched_generation(self):
        z=subprocess.check_output([sys.executable,'-I','-B','tie_reserve_stagger.py','EXAMPLE.json'])
        self.assertEqual(z,Path('EXAMPLE-RESULT.json').read_bytes())
        q=json.loads(Path('EXAMPLE.json').read_text())
        want=[[(7,1),(8,0)],[(5,0)],[(5,1),(8,0)],[(5,0)]]
        self.assertEqual(view(json.loads(z)),want)
        self.assertEqual(independent(**q),want)
        self.assertEqual([x['overlap_slots'] for x in json.loads(z)['results']],[2,1,1,2])
        for k in range(3):
            q['rows'][2][1]=k
            self.assertEqual(view(solve(**q)),independent(**q))
if __name__=='__main__':unittest.main()
