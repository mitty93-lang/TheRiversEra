from itertools import product
from collections import defaultdict
from functools import lru_cache
from random import Random
import json,sys,subprocess,unittest
from tie_joint_fault import solve

def direct(profiles,offers,storage_options,tie_fault_slots,mode):
    N=len(profiles[0]);prices={}
    for a,b in product(*storage_options):
        capA,pa=a;capB,pb=b;S=set(product(range(capA+1),range(capB+1)))
        for mask in product((False,True),repeat=len(offers)):
            want=[o for o,m in zip(offers,mask) if m]
            events=[]
            for miss in product((False,True),repeat=len(want)):
                D={d:{m for x,m in zip(want,miss) if x[2]==d} for t,c,d,L in want}
                if any(len(v)>1 for v in D.values()) or sum(True in v for v in D.values())>1:continue
                for off in ([None] if mode=="exclusive" and any(miss) else [None,*tie_fault_slots]):
                    for j in range(len(profiles)):events.append((j,off,tuple(None if m else o[3][j] for o,m in zip(want,miss))))
            def trial(s,K):
                @lru_cache(None)
                def go(t,state,cluster):
                    if t==N:return state==s
                    G=defaultdict(list)
                    for j,off,msg in cluster:
                        da,ga,db,gb,on=profiles[j][t];on=on and t!=off
                        G[(da,ga,db,gb,on,tuple(x for o,x in zip(want,msg) if o[0]==t))].append((j,off,msg))
                    a,b=state
                    for (da,ga,db,gb,on,msg),children in G.items():
                        if not any(v in S and go(t+1,v,tuple(children)) for x,y,q in product(range(ga+1),range(gb+1),range(-K*on,K*on+1)) for v in [(a+x-da-q,b+y-db+q)]):return False
                    return True
                return go(0,s,tuple(events))
            upper=max(capA,capB)+max(max(r[1],r[3]) for p in profiles for r in p)
            k=next((i for i in range(upper+1) if any(trial(s,i) for s in S)),None)
            if k is not None:
                cost=pa+pb+sum(o[1] for o in want);prices[cost]=min(k,prices.get(cost,k))
    return [(c,p) for c,p in sorted(prices.items()) if all(x>=c or y>p for x,y in prices.items())]

def view(z):return [(r["total_cost"],r["peak"]) for r in z["frontier"]]
class T(unittest.TestCase):
    def test_forward(self):
        R=Random(115017)
        for _ in range(38):
            def row():return [R.randrange(2) for i in range(5)]
            a=row();b=row()
            g=[[a,b,row()],[a,b,row()],[a,row(),row()]]
            O=[[R.randrange(3),R.randrange(1,4),R.randrange(2),[R.randrange(3) for j in g]] for i in range(2)]
            C=[[[0,0],[1,R.randrange(1,5)]],[[0,0],[1,R.randrange(1,5)]]]
            for mode in ("exclusive","joint"):
                q={"profiles":g,"offers":O,"storage_options":C,"tie_fault_slots":[_ % 3],"mode":mode}
                self.assertEqual(view(solve(**q)),direct(**q))
        print("76 independent exact matched fault frontiers / 1216 joint designs")
    def test_cli(self):
        with open("EXAMPLE.json") as f:d=json.load(f)
        z=json.loads(subprocess.check_output([sys.executable,"-I","-B","tie_joint_fault.py","EXAMPLE.json"]))
        self.assertEqual(view(z),[(8,0)])
        m=d|{"mode":"exclusive"}
        self.assertEqual(view(solve(**m)),[(5,1),(8,0)])
        self.assertEqual(view(z),direct(**d));self.assertEqual(view(solve(**m)),direct(**m))
if __name__=="__main__":unittest.main()
