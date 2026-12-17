import json,subprocess,sys,unittest
from itertools import product
from random import Random
from tie_scenarios import model

def oracle(caps,profiles):
    S=set(product(*(range(c+1) for c in caps)))
    def roots(p,k):
        init=set()
        for v in S:
            possible={v}
            for da,ga,db,gb,enabled in p:
                nxt=set();lim=k*enabled
                for a,b in possible:
                    for ua,ub,q in product(range(ga+1),range(gb+1),range(-lim,lim+1)):
                        t=(a+ua-da-q,b+ub-db+q)
                        if t in S:nxt.add(t)
                possible=nxt
            if v in possible:init.add(v)
        return init
    independent=[None]*len(profiles);common=None
    for q in range(4):
        sets=[roots(p,q) for p in profiles]
        for i,g in enumerate(sets):
            if g and independent[i] is None:independent[i]=q
        if common is None and set.intersection(*sets):common=q
    return independent,common
class Test(unittest.TestCase):
    def test_exact_forward_cartesian(self):
        rng=Random(75017)
        for _ in range(180):
            cap=[rng.randrange(2),rng.randrange(2)]
            seqs=[[[rng.randrange(3) for _ in range(4)]+[rng.randrange(2)] for _ in range(rng.randrange(1,4))] for _ in range(2)]
            p,c=oracle(cap,seqs);r=model(cap,seqs)
            self.assertEqual((r["per_scenario_peak"],r["common_peak"]),(p,c))
            if c is not None:
                for W,rows in zip(r["scenario_witnesses"],seqs):
                    self.assertEqual(W[0][0],r["initial"]);self.assertEqual(W[-1][1],r["initial"])
                    for (a,b,q),(da,ga,db,gb,on) in zip(W,rows):
                        self.assertTrue(0<=b[0]-a[0]+da+q<=ga and 0<=b[1]-a[1]+db-q<=gb)
                        self.assertLessEqual(abs(q),c*on)
    def test_cli(self):
        v=json.loads(subprocess.check_output([sys.executable,"-I","-B","tie_scenarios.py","EXAMPLE.json"]))
        self.assertEqual((v["per_scenario_peak"],v["common_peak"]),([0,0],1))
if __name__=="__main__":unittest.main()
