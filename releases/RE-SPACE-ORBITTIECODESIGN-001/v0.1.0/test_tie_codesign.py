from itertools import product
from collections import defaultdict
from functools import lru_cache
from random import Random
import unittest,sys,subprocess,json

def reference(cap,profiles,offers,fault):
    prices={};H=len(profiles[0]);S=set(product(*(range(x+1) for x in cap)))
    for mask in product((False,True),repeat=len(offers)):
        chosen=[a for a,m in zip(offers,mask) if m]
        events=[]
        for unseen in product((False,True),repeat=len(chosen)):
            if fault=="none" and any(unseen):continue
            if fault=="report" and sum(unseen)>1:continue
            if fault=="domain":
                groups=defaultdict(set)
                for a,m in zip(chosen,unseen):groups[a[2]].add(m)
                if any(len(s)>1 for s in groups.values()) or sum(True in s for s in groups.values())>1:continue
            for j in range(len(profiles)):
                events.append((j,tuple(None if m else a[3][j] for a,m in zip(chosen,unseen))))
        def trial(s,K):
            @lru_cache(None)
            def rec(t,x,cl):
                if t==H:return x==s
                groups=defaultdict(list)
                for j,received in cl:
                    groups[(tuple(profiles[j][t]),tuple(v for a,v in zip(chosen,received) if a[0]==t))].append((j,received))
                for ((da,ga,db,gb,on),r),nexts in groups.items():
                    possible=False
                    for g,h,q in product(range(ga+1),range(gb+1),range(-K*on,K*on+1)):
                        y=(x[0]+g-da-q,x[1]+h-db+q)
                        if y in S and rec(t+1,y,tuple(nexts)):
                            possible=True;break
                    if not possible:return False
                return True
            return rec(0,s,tuple(events))
        upper=max(cap)+max(max(r[1],r[3]) for p in profiles for r in p)
        p=next((i for i in range(upper+1) if any(trial(s,i) for s in S)),None)
        c=sum(a[1] for a in chosen)
        if p is not None:prices[c]=min(p,prices.get(c,p))
    return [(c,p) for c,p in sorted(prices.items()) if all(x>=c or y>p for x,y in prices.items())]

def view(d):return [(a["cost"],a["peak"]) for a in d["frontier"]]
from tie_codesign import solve
def simple(z):return [(x["total_cost"],x["peak"]) for x in z["frontier"]]
def direct(g,o,m,f):
    prices={}
    for (a,ca),(b,cb) in product(*m):
        for c,k in reference([a,b],g,o,f):
            n=ca+cb+c;prices[n]=min(k,prices.get(n,k))
    return [(c,k) for c,k in sorted(prices.items()) if all(y>=c or t>k for y,t in prices.items())]

class T(unittest.TestCase):
    def test_matched_independent_frontiers(self):
        R=Random(112017)
        for i in range(39):
            def row():return [R.randrange(2) for j in range(5)]
            a=row();b=row();g=[[a,b,row()],[a,b,row()],[a,row(),row()]]
            o=[[R.randrange(3),R.randrange(1,5),R.randrange(2),[R.randrange(3) for p in g]] for j in range(2)]
            m=[[[0,0],[1,R.randrange(1,5)]],[[0,0],[1,R.randrange(1,5)]]]
            for f in ("none","report","domain"):
                self.assertEqual(simple(solve(g,o,m,f)),direct(g,o,m,f))
        print("117 independent exact co-design frontiers / 1872 capacity-portfolio combinations")
    def test_complementarity(self):
        with open("EXAMPLE.json") as f:d=json.load(f)
        z=json.loads(subprocess.check_output([sys.executable,"-I","-B","tie_codesign.py","EXAMPLE.json"]))
        self.assertEqual(simple(z),[(0,1),(8,0)])
        self.assertEqual(simple(z),direct(d["profiles"],d["offers"],d["storage_options"],d["fault"]))
        self.assertEqual(simple(solve(**(d|{"offers":[]}))),[(0,1)])
        self.assertEqual(simple(solve(**(d|{"storage_options":[[[0,0]],[[0,0]]]}))),[(0,1)])
        self.assertEqual(simple(solve(**(d|{"fault":"none"}))),[(0,1),(5,0)])
if __name__=="__main__":unittest.main()
