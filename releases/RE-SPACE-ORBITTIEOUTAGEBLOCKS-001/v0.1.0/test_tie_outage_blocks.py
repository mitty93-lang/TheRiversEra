from itertools import product
from collections import defaultdict
from functools import lru_cache
from random import Random
import json,sys,subprocess,unittest

def direct(rows,storage_options,max_down,max_blocks):
    N=len(rows); answer=[]
    for L in range(1,max_blocks+1):
        events=[]
        for mask in product((False,True),repeat=N):
            gone=[i for i,x in enumerate(mask) if x]
            if len(gone)>max_down or sum(y and not x for x,y in zip((False,)+mask,mask))>L:continue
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
from tie_outage_blocks import solve
class T(unittest.TestCase):
    def test_independent_runs(self):
        G=Random(125017)
        for i in range(38):
            def row():return [G.randrange(2) for _ in range(5)]
            g=[row() for _ in range(5)]
            O=[[[0,0],[1,G.randrange(1,4)]],[[0,0],[1,G.randrange(1,4)]]]
            d=dict(rows=g,storage_options=O,max_down=1+i%4,max_blocks=2)
            self.assertEqual(view(solve(**d)),direct(**d))
        print("76 independent fragmentation frontiers / 304 capacity-budget combinations")
    def test_cli_and_cost_alternatives(self):
        with open("EXAMPLE.json") as f:d=json.load(f)
        z=json.loads(subprocess.check_output([sys.executable,"-I","-B","tie_outage_blocks.py","EXAMPLE.json"]))
        self.assertEqual(view(z),[[(6,1)],[(12,2),(13,1)]])
        self.assertEqual(view(z),direct(**d))
        d["storage_options"]=[[[0,0]],[[0,0],[1,3],[2,6]]]
        self.assertEqual(view(solve(**d)),[[(6,1)],[]])
        self.assertEqual(view(solve(**d)),direct(**d))
if __name__=="__main__":unittest.main()
