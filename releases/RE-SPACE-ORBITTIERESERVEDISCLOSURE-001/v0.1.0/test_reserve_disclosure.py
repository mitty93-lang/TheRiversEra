from itertools import product
from pathlib import Path
from functools import lru_cache
from random import Random
from collections import defaultdict
import json,sys,subprocess,unittest

def independent(rows,storage_options,calendars,restored_floor,grace_by_site,hold_by_site,rating_options,lag_profiles,reveal_options):
    N=len(rows); fronts=[]
    for reveal in sorted(set(map(tuple,reveal_options))):
        Z=[(base,L) for base in [(-1,0,0),*map(tuple,calendars)] for L in sorted(set(map(tuple,lag_profiles)))]
        grace=max(g+w+max(L) for g,w in zip(grace_by_site,hold_by_site) for L in lag_profiles)
        points=set()
        for (a,c),(b,d) in product(*storage_options):
            S=set(product(range(a+1),range(b+1)))
            def trial(start,pos,neg):
                @lru_cache(None)
                def go(t,s,cluster,count):
                    if t==N:return s==start
                    G=defaultdict(list)
                    for j in cluster:
                        (u,v,w),L=Z[j];G[(u<=t<u+v,u<=t<u+w,tuple(x if t>=r else -1 for x,r in zip(L,reveal)))].append(j)
                    da,ga,db,gb,on=rows[t]
                    for (fo,ro,_),children in G.items():
                        if not (fo or ro) and count is None:C=None
                        else:
                            previous=count if count is not None else (0,0)
                            available=(not ro,not fo)
                            C=tuple(min(grace,h+1) if on else 0 for h,on in zip(previous,available))
                        def meets(z):
                            return all(z[k]>=restored_floor[k] for j in children for k in (0,1)
                                if C is not None and grace_by_site[k]+Z[j][1][k]<=C[k]<grace_by_site[k]+Z[j][1][k]+hold_by_site[k])
                        x,y=s;p=pos*int(not fo);n=neg*int(not ro)
                        V=((x+g-da-q,y+h-db+q) for g,h,q in product(range(ga+1),range(gb+1),range(-n,p+1)))
                        if not any(z in S and meets(z) and go(t+1,z,tuple(children),C) for z in V):return False
                    return True
                return go(0,start,tuple(range(len(Z))),None)
            for pos,neg in product(*rating_options):
                if any(trial(s,pos,neg) for s in S):
                    points.add((c+d,pos,neg))
        fronts.append(sorted(x for x in points if not any(y!=x and all(a<=b for a,b in zip(y,x)) for y in points)))
    return fronts

def view(z):return [[(a["cost"],*a["ratings"]) for a in r["frontier"]] for r in z["results"]]
from tie_reserve_disclosure import solve
class T(unittest.TestCase):
    def test_independent(self):
        R=Random(135017)
        for i in range(24):
            rows=[[*(R.randrange(2) for _ in range(4)),1] for t in range(6)]
            m=[[[0,0],[1,R.randrange(1,5)]],[[0,0],[1,R.randrange(1,5)]]]
            q=dict(rows=rows,storage_options=m,calendars=[[0,1,2],[0,2,1]],restored_floor=[R.randrange(2),R.randrange(2)],grace_by_site=[1,1],hold_by_site=[2,2],rating_options=[[0,1],[0,1]],lag_profiles=[[0,1],[1,0]],reveal_options=[[0,0],[1,6],[6,2],[6,6]])
            self.assertEqual(view(solve(**q)),independent(**q))
        print("96 independent disclosure-timing frontiers / 1536 capacity-rating choices")




    def test_worked_and_matched_lag_control(self):
        z=subprocess.check_output([sys.executable,'-I','-B','tie_reserve_disclosure.py','EXAMPLE.json'])
        self.assertEqual(z,Path('EXAMPLE-RESULT.json').read_bytes())
        d=json.loads(Path('EXAMPLE.json').read_text());view0=view(json.loads(z))
        self.assertEqual(view0,independent(**d))
        cases={tuple(t['reveal_slots']):f for t,f in zip(json.loads(z)['results'],view0)}
        for t in [(0,6),(1,6),(6,0),(6,1)]:self.assertEqual(cases[t],[(5,1,0),(8,0,0)])
        for t in [(2,6),(6,2),(6,6)]:self.assertEqual(cases[t],[(5,1,1),(7,1,0),(8,0,0)])
        d['lag_profiles'].append([0,0])
        self.assertEqual(view(solve(**d)),independent(**d))
        self.assertEqual(view(solve(**d))[0],cases[(6,6)])
if __name__=='__main__':unittest.main()
