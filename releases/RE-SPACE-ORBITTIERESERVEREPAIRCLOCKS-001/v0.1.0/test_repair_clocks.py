from itertools import product
from pathlib import Path
from functools import lru_cache
from random import Random
from collections import defaultdict
import json,sys,subprocess,unittest

def independent(rows,storage_options,calendars,restored_floor,grace_by_site,hold_by_site,rating_options,clock_options):
    N=len(rows); fronts=[]
    for tag in clock_options:
        Z=[(-1,0,0)]+list(map(tuple,calendars))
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
                        u,v,w=Z[j];G[(u<=t<u+v,u<=t<u+w)].append(j)
                    da,ga,db,gb,on=rows[t]
                    for (fo,ro),children in G.items():
                        if not (fo or ro) and count is None:C=None
                        else:
                            previous=count if count is not None else (0,0)
                            available=(not(fo or ro),)*2 if tag=="common" else (not ro,not fo)
                            C=tuple(min(grace,h+1) if on else 0 for h,on in zip(previous,available))
                        deadline=tuple(f if C is not None and g<=age<g+w else 0 for f,g,w,age in zip(restored_floor,grace_by_site,hold_by_site,C if C is not None else [0,0]))
                        x,y=s;p=pos*int(not fo);n=neg*int(not ro)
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
from tie_reserve_repair_clocks import solve
class T(unittest.TestCase):
    def test_independent(self):
        R=Random(135017)
        for i in range(36):
            rows=[[*(R.randrange(2) for _ in range(4)),1] for t in range(6)]
            m=[[[0,0],[1,R.randrange(1,5)]],[[0,0],[1,R.randrange(1,5)]]]
            q=dict(rows=rows,storage_options=m,calendars=[[0,1,2],[0,2,1],[1,1,0]],restored_floor=[R.randrange(2),R.randrange(2)],grace_by_site=[1,2],hold_by_site=[2,2],rating_options=[[0,1],[0,1]],clock_options=["common","incoming"])
            self.assertEqual(view(solve(**q)),independent(**q))
        print("72 independent repair-clock frontiers / 1152 capacity-rating choices")


    def test_worked_and_generation_control(self):
        z=subprocess.check_output([sys.executable,'-I','-B','tie_reserve_repair_clocks.py','EXAMPLE.json'])
        self.assertEqual(z,Path('EXAMPLE-RESULT.json').read_bytes())
        q=json.loads(Path('EXAMPLE.json').read_text())
        self.assertEqual(view(json.loads(z)),[[(10,0,0)],[(7,1,0),(8,0,1),(10,0,0)]])
        self.assertEqual(view(json.loads(z)),independent(**q))
        for k in range(3):
            q['rows'][2][1]=k
            self.assertEqual(view(solve(**q)),independent(**q))
if __name__=='__main__':unittest.main()
