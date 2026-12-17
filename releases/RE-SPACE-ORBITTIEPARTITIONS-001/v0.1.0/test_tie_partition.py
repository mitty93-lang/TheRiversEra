from itertools import product
from random import Random
import json,subprocess,sys,unittest
from tie_partition import model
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
class T(unittest.TestCase):
    def test_direct_policy_compatibility(self):
        g=Random(85017);part=[[0,0,0],[0,0,1],[0,1,2]]
        for _ in range(90):
            def row():return [g.randrange(2) for i in range(5)]
            a=row();b=row();p=[[a,b,row()],[a,b,row()],[a,row(),row()]]
            c=[1,g.randrange(2)]
            d=model(c,p,part)
            for label,q in (("staged",part),("full",[[0,1,2]]*3)):
                self.assertEqual(d[label]["peak"] if d[label] else None,oracle(c,p,q))
    def test_cli_and_refinement(self):
        q=json.loads(subprocess.check_output([sys.executable,"-I","-B","tie_partition.py","EXAMPLE.json"]))
        self.assertEqual([q[x]["peak"] for x in ("full","staged")],[1,2])
        with self.assertRaises(ValueError):model([0,0],[[[0]*5]*2]*2,[[0,1],[0,0]])
if __name__=="__main__":unittest.main()
