from itertools import product
from random import Random
import json,subprocess,sys,unittest
from tie_reveal import solve

def forward(rows,cap,start,k,j):
    states={(start,())}
    for i,(da,ga,db,gb,on) in enumerate(rows):
        nxt=set()
        for (s,t),pre in states:
            for a,b,q in product(range(ga+1),range(gb+1),range(-on*k,on*k+1)):
                u,v=s+a-da-q,t+b-db+q
                if 0<=u<=cap[0] and 0<=v<=cap[1]:
                    key=pre+((a,b,q),) if i<j else pre
                    nxt.add(((u,v),key))
        states=nxt
    return {pre for v,pre in states if v==start}
def oracle(cap,p):
    j=next((i for i,(a,b) in enumerate(zip(*p)) if a!=b),len(p[0]))
    early=late=None
    for k in range(4):
        for s in product(*(range(c+1) for c in cap)):
            g,h=[forward(r,cap,s,k,j) for r in p]
            if g and h and early is None:early=k
            if g&h and late is None:late=k
    return early,late
class Tests(unittest.TestCase):
    def test_exhaustive_pre_reveal_actions(self):
        g=Random(8202026)
        for _ in range(144):
            def row():return [g.randrange(2) for i in range(5)]
            prefix=[row() for n in range(g.randrange(3))]
            profiles=[prefix+[row(),row()] for k in range(2)]
            cap=[g.randrange(2),g.randrange(2)]
            a,b=oracle(cap,profiles);d=solve(cap,profiles)
            self.assertEqual(tuple(d[x]["peak"] if d[x] else None for x in ("disclosed","delayed")),(a,b))
            if d["delayed"]:
                q,r=d["delayed"]["paths"];j=d["identical_prefix_slots"]
                self.assertEqual(q[:j],r[:j])
    def test_cli(self):
        q=json.loads(subprocess.check_output([sys.executable,"-I","-B","tie_reveal.py","EXAMPLE.json"]))
        self.assertEqual([q[k]["peak"] for k in ("disclosed","delayed")],[0,1])
if __name__=="__main__":unittest.main()
