from itertools import product
from collections import defaultdict
from functools import lru_cache
from random import Random
import unittest,sys,subprocess,json
from tie_signal_domains import solve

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
class T(unittest.TestCase):
    def test_forward(self):
        G=Random(105017)
        for _ in range(37):
            def row():return [G.randrange(2) for i in range(5)]
            a=row();b=row();p=[[a,b,row()],[a,b,row()],[a,row(),row()]]
            c=[1,G.randrange(2)]
            o=[[G.randrange(3),G.randrange(1,5),G.randrange(3),[G.randrange(3) for j in p]] for i in range(3)]
            for f in ("none","report","domain"):self.assertEqual(view(solve(c,p,o,f)),reference(c,p,o,f))
        print("111 independent exact frontiers / 888 portfolio checks")
    def test_cli_and_group_intervention(self):
        with open("EXAMPLE.json") as f:d=json.load(f)
        z=json.loads(subprocess.check_output([sys.executable,"-I","-B","tie_signal_domains.py","EXAMPLE.json"]))
        self.assertEqual(view(z),[(0,1),(5,0)])
        for fault,k in (("none",2),("report",4),("domain",5)):
            x=d|{"fault":fault}
            self.assertEqual(view(solve(**x)),[(0,1),(k,0)])
            self.assertEqual(view(solve(**x)),reference(**x))
        d["offers"][3][0]=2
        self.assertEqual(view(solve(**d)),[(0,1),(6,0)])
        self.assertEqual(view(solve(**d)),reference(**d))
        d["offers"][2][2]=1
        self.assertEqual(view(solve(**d)),[(0,1),(4,0)])
        self.assertEqual(view(solve(**d)),reference(**d))
if __name__=="__main__":unittest.main()
