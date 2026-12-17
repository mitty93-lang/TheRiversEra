from itertools import product
from random import Random
import json,subprocess,sys,unittest
def oracle(cap,profiles,parts):
    S=set(product(*(range(c+1) for c in cap)))
    def paths(rows,i,k):
        d=[(i,())]
        for da,ga,db,gb,on in rows:
            new=[]
            for (a,b),path in d:
                for x,y,q in product(range(ga+1),range(gb+1),range(-k*on,k*on+1)):
                    s,t=a+x-da-q,b+y-db+q
                    if (s,t) in S:new.append(((s,t),path+((x,y,q),)))
            d=new
        return {p for v,p in d if v==i}
    def agree(i,common,choices):
        if i==len(choices):return True
        for p in choices[i]:
            d={(t,x[i]):a for t,(x,a) in enumerate(zip(parts,p))}
            if all(z not in common or common[z]==a for z,a in d.items()) and agree(i+1,common|d,choices):return True
        return False
    for k in range(4):
        for s in S:
            groups=[paths(p,s,k) for p in profiles]
            if agree(0,{},groups):return k
from tie_signal_plan import solve

def reference(cap,profiles,offers):
    costs={}
    for picks in product((False,True),repeat=len(offers)):
        part=[]
        for t in range(len(profiles[0])):
            # Pairwise equivalence instead of production signature grouping.
            def equal(i,j):
                return all(profiles[i][z]==profiles[j][z] for z in range(t+1)) and all(not on or a>t or labels[i]==labels[j] for on,(a,c,labels) in zip(picks,offers))
            part.append([min(j for j in range(len(profiles)) if equal(i,j)) for i in range(len(profiles))])
        p=oracle(cap,profiles,part)
        c=sum(z[1] for x,z in zip(picks,offers) if x)
        if p is not None:costs[c]=min(p,costs.get(c,p))
    return [(c,p) for c,p in sorted(costs.items()) if all(x>=c or y>p for x,y in costs.items())]

class Test(unittest.TestCase):
    def test_independent_frontiers(self):
        r=Random(92017)
        for _ in range(72):
            def row():return [r.randrange(2) for t in range(5)]
            a=row();b=row()
            g=[[a,b,row()],[a,b,row()],[a,row(),row()]]
            cap=[1,r.randrange(2)]
            offers=[[r.randrange(3),r.randrange(1,4),[r.randrange(2) for j in g]] for i in range(3)]
            z=solve(cap,g,offers)
            self.assertEqual([(x["cost"],x["peak"]) for x in z["frontier"]],reference(cap,g,offers))
        print("72 independently enumerated small frontiers / 576 portfolios")
    def test_cli_and_complementarity(self):
        with open("EXAMPLE.json") as h:d=json.load(h)
        z=json.loads(subprocess.check_output([sys.executable,"-I","-B","tie_signal_plan.py","EXAMPLE.json"]))
        p=[(x["cost"],x["peak"]) for x in z["frontier"]]
        self.assertEqual(p,reference(**d))
        self.assertEqual([c for c,k in p],[0,2])
        self.assertGreater(p[0][1],p[1][1])
        self.assertEqual(solve(d["cap"],d["profiles"],[d["offers"][0]])["frontier"][-1]["peak"],p[0][1])
        self.assertEqual(solve(d["cap"],d["profiles"],[d["offers"][1]])["frontier"][-1]["peak"],p[0][1])

if __name__=="__main__":unittest.main()
