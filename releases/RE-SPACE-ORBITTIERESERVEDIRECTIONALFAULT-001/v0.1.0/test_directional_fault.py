from itertools import product
from pathlib import Path
from functools import lru_cache
from random import Random
from collections import defaultdict
import json,sys,subprocess,unittest

def independent(rows,storage_options,outages,restored_floor,grace_by_site,hold_by_site,rating_options,fault_options):
    N=len(rows); fronts=[]
    for kinds in fault_options:
        Z=[(-1,0,0)]+[(a,n,{"forward":1,"reverse":2,"joint":3}[z]) for a,n in outages for z in kinds]
        grace=max(g+w for g,w in zip(grace_by_site,hold_by_site))
        points=set()
        for (a,c),(b,d) in product(*storage_options):
            S=set(product(range(a+1),range(b+1)))
            def trial(start,pos,neg):
                @lru_cache(None)
                def go(t,s,cluster,count):
                    if t==N:return s==start
                    G=defaultdict(list)
                    for j in cluster:
                        u,v,kind=Z[j];G[kind if u<=t<u+v else 0].append(j)
                    da,ga,db,gb,on=rows[t]
                    for flags,children in G.items():
                        available=not flags
                        C=None if count is None else min(grace,count+1)
                        # A fresh down-state sets zero elapsed healthy slots.
                        if not available:C=0
                        deadline=tuple(f if available and count is not None and g<=C<g+w else 0 for f,g,w in zip(restored_floor,grace_by_site,hold_by_site))
                        x,y=s;p=pos*int(flags&1==0);n=neg*int(flags&2==0)
                        V=((x+g-da-q,y+h-db+q) for g,h,q in product(range(ga+1),range(gb+1),range(-n,p+1)))
                        if not any(z in S and all(x>=y for x,y in zip(z,deadline)) and go(t+1,z,tuple(children),C) for z in V):return False
                    return True
                return go(0,start,tuple(range(len(Z))),None)
            for pos,neg in product(*rating_options):
                if any(trial(s,pos,neg) for s in S):
                    points.add((c+d,pos,neg))
        fronts.append(sorted(x for x in points if not any(y!=x and all(a<=b for a,b in zip(y,x)) for y in points)))
    return fronts

def view(z):return [[(a["cost"],*a["ratings"]) for a in r["frontier"]] for r in z["results"]]
from tie_reserve_directional_fault import solve
class T(unittest.TestCase):
    def test_independent(self):
        R=Random(135017)
        for i in range(36):
            rows=[[*(R.randrange(2) for _ in range(4)),1] for t in range(6)]
            m=[[[0,0],[1,R.randrange(1,5)]],[[0,0],[1,R.randrange(1,5)]]]
            q=dict(rows=rows,storage_options=m,outages=[[0,1],[1,1],[0,2]],restored_floor=[R.randrange(2),R.randrange(2)],grace_by_site=[1,2],hold_by_site=[2,2],rating_options=[[0,1],[0,1]],fault_options=[["forward"],["reverse"],["forward","reverse"],["forward","reverse","joint"]])
            self.assertEqual(view(solve(**q)),independent(**q))
        print("144 independent scenario frontiers / 2304 capacity-rating choices")

    def test_worked_and_generation_control(self):
        z=subprocess.check_output([sys.executable,'-I','-B','tie_reserve_directional_fault.py','EXAMPLE.json'])
        self.assertEqual(z,Path('EXAMPLE-RESULT.json').read_bytes())
        q=json.loads(Path('EXAMPLE.json').read_text())
        v=view(json.loads(z))
        self.assertEqual(v,independent(**q))
        self.assertNotEqual(v[0],v[1])
        self.assertEqual(v, [[(8,0,1)],[(7,1,1),(8,0,1)],[(8,0,1)],[(8,0,1)]])
        for k in range(3):
            q['rows'][2][1]=k
            self.assertEqual(view(solve(**q)),independent(**q))
if __name__=='__main__':unittest.main()
