from itertools import product
from functools import lru_cache
from random import Random
import json,subprocess,sys,unittest
from tie_signal_error import solve

def reference(cap,profiles,offers,fault):
    prices={};N=len(profiles[0]);S=set(product(*(range(x+1) for x in cap)))
    for buy in product((False,True),repeat=len(offers)):
        os=[o for o,on in zip(offers,buy) if on]
        alph=[sorted(set(x)) for t,c,x in os]
        events=[]
        for j in range(len(profiles)):
            options=[tuple(a)+(-1,) if fault=="erasure" else a if fault=="substitution" else [os[i][2][j]] for i,a in enumerate(alph)]
            for w in product(*options):
                dif=[v for v,o in zip(w,os) if v!=o[2][j]]
                if len(dif)>int(fault!="none") or (fault=="erasure" and any(v!=-1 for v in dif)):continue
                events.append((j,w))
        def trial(s,K):
            @lru_cache(None)
            def go(t,state,cl):
                if t==N:return state==s
                observations={}
                for j,r in cl:
                    obs=(tuple(profiles[j][t]),tuple(v for v,o in zip(r,os) if o[0]==t))
                    observations.setdefault(obs,[]).append((j,r))
                a,b=state
                for ((da,ga,db,gb,on),report),branch in observations.items():
                    successors=[(a+x-da-q,b+y-db+q) for x,y,q in product(range(ga+1),range(gb+1),range(-K*on,K*on+1))]
                    if not any(z in S and go(t+1,z,tuple(branch)) for z in successors):return False
                return True
            return go(0,s,tuple(events))
        Kmax=max(cap)+max(max(r[1],r[3]) for p in profiles for r in p)
        k=next((n for n in range(Kmax+1) if any(trial(s,n) for s in S)),None)
        if k is not None:
            c=sum(o[1] for o in os);prices[c]=min(k,prices.get(c,k))
    return [(c,p) for c,p in sorted(prices.items()) if all(d>=c or z>p for d,z in prices.items())]

def frontier(d):return [(x["cost"],x["peak"]) for x in d["frontier"]]

class T(unittest.TestCase):
    def test_independent(self):
        R=Random(102017)
        for _ in range(38):
            def row():return [R.randrange(2) for j in range(5)]
            a=row();b=row()
            g=[[a,b,row()],[a,b,row()],[a,row(),row()]]
            o=[[R.randrange(3),R.randrange(1,4),[R.randrange(3) for j in g]] for i in range(3)]
            c=[1,R.randrange(2)]
            for f in ("none","erasure","substitution"):
                self.assertEqual(frontier(solve(c,g,o,f)),reference(c,g,o,f))
        print("114 independent physical-policy frontiers / 912 portfolio checks")
    def test_golden(self):
        with open("EXAMPLE.json") as h:d=json.load(h)
        z=json.loads(subprocess.check_output([sys.executable,"-I","-B","tie_signal_error.py","EXAMPLE.json"]))
        self.assertEqual(frontier(z),[(0,1),(6,0)])
        for f,k in (("none",2),("erasure",4),("substitution",6)):
            q=d|{"fault":f};self.assertEqual(frontier(solve(**q)),[(0,1),(k,0)])
            self.assertEqual(reference(**q),[(0,1),(k,0)])
        for o in d["offers"]:
            if o[1]==2:o[0]=2
        self.assertEqual(frontier(solve(**d)),[(0,1)])
        self.assertEqual(frontier(solve(**d)),reference(**d))
if __name__=="__main__":unittest.main()
