from itertools import product
from functools import lru_cache
from random import Random
import json,subprocess,sys,unittest
from tie_signal_loss import solve

def reference(cap,profiles,offers,loss):
    pots={}
    n=len(offers);N=len(profiles[0])
    S=set(product(*(range(x+1) for x in cap)))
    for mask in product((False,True),repeat=n):
        bought=[i for i,x in enumerate(mask) if x]
        # Generate independent action groups online from the current observation
        # and recurse over the next outcome rather than expanding static labels.
        E=tuple((i,f) for i in range(len(profiles)) for f in ([None,*bought] if loss else [None]))
        def trial(start,lim):
            @lru_cache(None)
            def future(t,state,cluster):
                if t==N:return state==start
                outcomes={}
                for j,f in cluster:
                    row=tuple(profiles[j][t])
                    reports=tuple(None if f==i else offers[i][2][j] for i in bought if offers[i][0]==t)
                    outcomes.setdefault((row,reports),[]).append((j,f))
                for ((da,ga,db,gb,on),r),branches in outcomes.items():
                    a,b=state
                    good=False
                    for x,y,q in product(range(ga+1),range(gb+1),range(-lim*on,lim*on+1)):
                        nxt=(a+x-da-q,b+y-db+q)
                        if nxt in S and future(t+1,nxt,tuple(branches)):
                            good=True;break
                    if not good:return False
                return True
            return future(0,start,E)
        p=next((i for i in range(1+max(cap)+max(max(r[1],r[3]) for p in profiles for r in p)) if any(trial(s,i) for s in S)),None)
        c=sum(offers[i][1] for i in bought)
        if p is not None:pots[c]=min(p,pots.get(c,p))
    return [(c,p) for c,p in sorted(pots.items()) if all(k>=c or v>p for k,v in pots.items())]

class T(unittest.TestCase):
    def test_independent_fault_frontiers(self):
        R=Random(95017)
        for _ in range(48):
            def row():return [R.randrange(2) for j in range(5)]
            a=row(); b=row()
            g=[[a,b,row()],[a,b,row()],[a,row(),row()]]
            c=[R.randrange(2),1]
            o=[[R.randrange(3),R.randrange(1,4),[R.randrange(2) for j in g]] for i in range(3)]
            for f in (0,1):
                z=solve(c,g,o,f)
                self.assertEqual([(x["cost"],x["peak"]) for x in z["frontier"]],reference(c,g,o,f))
        print("96 independent physical-policy frontiers / 768 portfolio checks")
    def test_cli_redundancy_and_late_observation(self):
        with open("EXAMPLE.json") as f:d=json.load(f)
        def pairs(v):return [(x["cost"],x["peak"]) for x in v["frontier"]]
        z=json.loads(subprocess.check_output([sys.executable,"-I","-B","tie_signal_loss.py","EXAMPLE.json"]))
        self.assertEqual(pairs(z),[(0,1),(4,0)])
        self.assertEqual(pairs(z),reference(**d))
        self.assertEqual(pairs(solve(**(d|{"loss":0}))),[(0,1),(2,0)])
        d["offers"][2][0]=2
        self.assertEqual(pairs(solve(**d)),[(0,1)])
        self.assertEqual(pairs(solve(**d)),reference(**d))
if __name__=="__main__":unittest.main()
