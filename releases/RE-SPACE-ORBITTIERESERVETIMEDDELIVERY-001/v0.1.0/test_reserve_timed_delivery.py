from fractions import Fraction
from itertools import product
from pathlib import Path
from functools import lru_cache
from random import Random
from collections import defaultdict
import json,sys,subprocess,unittest

def independent(rows,storage_options,outages,restored_floor,grace_options,hold_by_site,rating_options,loss_efficiency,loss_sets):
    N=len(rows); fronts=[]
    for loss,starts in product(loss_sets,grace_options):
        Z=[(a,n,t) for a,n in [(-1,0),*outages] for t in sorted(loss)]
        grace=max(g+w for g,w in zip(starts,hold_by_site))
        points=set()
        for (a,c),(b,d) in product(*storage_options):
            S=set(product(range(a+1),range(b+1)))
            def trial(start,pos,neg):
                @lru_cache(None)
                def go(t,s,cluster,count):
                    if t==N:return s==start
                    G=defaultdict(list)
                    for j in cluster:
                        u,v,k=Z[j];G[(not u<=t<u+v,t==k)].append(j)
                    da,ga,db,gb,on=rows[t]
                    for (available,low),children in G.items():
                        ea,eb=map(Fraction,loss_efficiency if low else (1,1))
                        C=None if count is None else min(grace,count+1)
                        # A fresh down-state sets zero elapsed healthy slots.
                        if not available:C=0
                        deadline=tuple(f if available and count is not None and g<=C<g+w else 0 for f,g,w in zip(restored_floor,starts,hold_by_site))
                        x,y=s;p=pos*available;n=neg*available
                        V=((x+g-da-max(q,0)+max(0,-q)*eb.numerator//eb.denominator,
                            y+h-db-max(-q,0)+max(0,q)*ea.numerator//ea.denominator)
                           for g,h,q in product(range(ga+1),range(gb+1),range(-n,p+1)))
                        if not any(z in S and all(x>=y for x,y in zip(z,deadline)) and go(t+1,z,tuple(children),C) for z in V):return False
                    return True
                return go(0,start,tuple(range(len(Z))),None)
            for pos,neg in product(*rating_options):
                if any(trial(s,pos,neg) for s in S):
                    points.add((c+d,pos,neg))
        fronts.append(sorted(x for x in points if not any(y!=x and all(a<=b for a,b in zip(y,x)) for y in points)))
    return fronts

def view(z):return [[(a["cost"],*a["ratings"]) for a in r["frontier"]] for r in z["results"]]
from tie_reserve_timed_delivery import solve
class T(unittest.TestCase):
    def test_independent(self):
        R=Random(135017)
        for i in range(20):
            rows=[[*(R.randrange(2) for _ in range(4)),1] for t in range(6)]
            m=[[[0,0],[1,R.randrange(1,5)]],[[0,0],[1,R.randrange(1,5)]]]
            q=dict(rows=rows,storage_options=m,outages=[[0,1],[1,1],[0,2]],restored_floor=[R.randrange(2),R.randrange(2)],grace_options=[[1,2],[2,1]],hold_by_site=[2,2],rating_options=[[0,1,2],[0,1,2]],loss_efficiency=["1/2",1],loss_sets=[[0],[1],[1,2]])
            self.assertEqual(view(solve(**q)),independent(**q))
        print("120 independent time-of-loss frontiers / 4320 capacity-rating choices")


    def test_worked_equal_count_and_uncertainty(self):
        z=subprocess.check_output([sys.executable,'-I','-B','tie_reserve_timed_delivery.py','EXAMPLE.json'])
        self.assertEqual(z,Path('EXAMPLE-RESULT.json').read_bytes())
        q=json.loads(Path('EXAMPLE.json').read_text());L=view(json.loads(z))
        self.assertEqual(independent(**q),L)
        base=[(5,1,1),(7,1,0),(8,0,0)]
        severe=[(7,2,1),(8,0,0)]
        self.assertEqual(L[1::2],[base,severe,base,base,base,base,severe,base])
        self.assertTrue(all(x==[(5,0,0)] for x in L[::2]))
if __name__=='__main__':unittest.main()
