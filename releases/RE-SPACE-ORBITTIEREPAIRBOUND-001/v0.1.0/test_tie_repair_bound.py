from itertools import product
from collections import defaultdict
from functools import lru_cache
from random import Random
import json,sys,subprocess,unittest
from tie_repair_bound import solve

def direct(rows,storage_options,outage_starts,max_duration):
    N=len(rows); answer=[]
    for L in range(max_duration+1):
        events=[]
        for mask in product((False,True),repeat=N):
            gone=[i for i,x in enumerate(mask) if x]
            if gone and (gone[0] not in outage_starts or len(gone)>L or gone[-1]-gone[0]+1!=len(gone)):continue
            events.append(mask)
        price={}
        for (a,c),(b,d) in product(*storage_options):
            stocks=set(product(range(a+1),range(b+1)))
            def feasible(start,K):
                @lru_cache(None)
                def run(t,s,cl):
                    if t==N:return s==start
                    groups=defaultdict(list)
                    da,ga,db,gb,on=rows[t]
                    for j in cl:groups[bool(on and not events[j][t])].append(j)
                    for enabled,children in groups.items():
                        e=K*enabled
                        x,y=s
                        nxt=((x+u-da-q,y+v-db+q) for u,v,q in product(range(ga+1),range(gb+1),range(-e,e+1)))
                        if not any(z in stocks and run(t+1,z,tuple(children)) for z in nxt):return False
                    return True
                return run(0,start,tuple(range(len(events))))
            mx=max(a,b)+max(max(r[1],r[3]) for r in rows)
            q=next((i for i in range(mx+1) if any(feasible(s,i) for s in stocks)),None)
            p=c+d
            if q is not None:price[p]=min(q,price.get(p,q))
        answer.append([(c,p) for c,p in sorted(price.items()) if all(x>=c or y>p for x,y in price.items())])
    return answer

def view(z):return [[(x["cost"],x["peak"]) for x in r["frontier"]] for r in z["results"]]
class T(unittest.TestCase):
    def test_forward(self):
        R=Random(122017)
        for _ in range(35):
            def row():return [R.randrange(2) for j in range(5)]
            g=[row() for j in range(4)]
            options=[[[0,0],[1,R.randrange(1,5)]],[[0,0],[1,R.randrange(1,5)]]]
            starts=[j for j in range(4) if R.randrange(2)]
            z=solve(g,options,starts,3)
            self.assertEqual(view(z),direct(g,options,starts,3))
        print("140 independent exact duration frontiers / 560 capacity-duration combinations")
    def test_cli(self):
        z=json.loads(subprocess.check_output([sys.executable,"-I","-B","tie_repair_bound.py","EXAMPLE.json"]))
        with open("EXAMPLE.json") as f:q=json.load(f)
        self.assertEqual(view(z),[[(0,1)],[(3,1)],[(6,1)],[(6,2)]])
        self.assertEqual(view(z),direct(**q))
        # With a guaranteed later opening remove the third-slot interruption.
        self.assertEqual(view(solve(**(q|{"max_duration":2})))[-1],[(6,1)])
if __name__=="__main__":unittest.main()
