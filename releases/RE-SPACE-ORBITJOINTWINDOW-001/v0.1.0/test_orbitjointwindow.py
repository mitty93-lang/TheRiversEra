from fractions import Fraction as F
from itertools import product
from pathlib import Path
import json,subprocess,sys,unittest
from orbitjointwindow import solve
HERE=Path(__file__).parent
EX=json.loads((HERE/"EXAMPLE.json").read_text())

def direct(s,p):
    routes=[(s["start"],s["capacity_j"],False,F(1))]
    for _ in range(s["steps"]):
        routes=[(b,min(s["capacity_j"],e-d),fail or e<d,w*(F(c)+p*F(m)))
                for at,e,fail,w in routes for a,b,d,c,m in s["outcomes"] if at==a]
    assert sum(w for _,_,_,w in routes)==1
    return sum(w for _,_,fail,w in routes if fail)-F(s["risk_limit"])

class Qualification(unittest.TestCase):
    def test_positive_sum_excludes_when_individual_caps_are_possible(self):
        r=solve(EX)
        self.assertEqual(r["length_enclosure"],["0","0"])
        c,=r["partition"]
        self.assertEqual(c["positive_sum_witness"],["A","B"])
        self.assertLess(direct(EX["models"]["A"],F(0)),0)
        self.assertLess(direct(EX["models"]["B"],F(1)),0)
    def test_boundary_singleton_not_excluded(self):
        x=json.loads(json.dumps(EX))
        for s in x["models"].values():s["risk_limit"]="1/2"
        x["interval"]=["1/2","1/2"]
        self.assertEqual(solve(x)["partition"][0]["status"],"within_all")
    def test_exact_common_nonempty_window(self):
        x=json.loads(json.dumps(EX));x["depth"]=6
        for s in x["models"].values():s["risk_limit"]="3/4"
        a,b=map(F,solve(x)["length_enclosure"])
        self.assertTrue(a<=F(1,2)<=b); self.assertLessEqual(b-a,F(1,32))
    def test_weighted_path_enclosure_and_nested_partition(self):
        patterns=[(0,1),(1,-1),("1/3","1/2"),("1/2",0)]
        n=0
        for weights,steps,cap,capidx in product(product(patterns,repeat=2),range(4),range(3),range(3)):
            models={}
            for j,name in enumerate(("A","B")):
                a,b=map(F,weights[j])
                rows=[[0,0,j-1,str(a),str(b)],[0,1,2-j,str(1-a),str(-b)],
                      [1,0,1,str(1-a),str(-b)],[1,1,-1,str(a),str(b)]]
                models[name]={"states":2,"start":0,"capacity_j":cap,"steps":steps,
                              "risk_limit":str(F((capidx+j)%3,2)),"outcomes":rows}
            case={"interval":[0,1],"depth":1,"models":models}
            prev=[F(0),F(1)]
            for depth in (1,4):
                r=solve(dict(case,depth=depth)); l,u=map(F,r["length_enclosure"])
                self.assertTrue(prev[0]<=l<=u<=prev[1]);prev=[l,u]
                last=F(0)
                for cell in r["partition"]:
                    a,b=map(F,cell["interval"]);self.assertEqual(last,a);last=b
                    for p in (a,(a+b)/2,b):
                        excess={k:direct(s,p) for k,s in models.items()}
                        for k,v in excess.items():
                            lo,hi=map(F,cell["excess_enclosures"][k]); self.assertTrue(lo<=v<=hi)
                        if cell["status"]=="within_all": self.assertLessEqual(max(excess.values()),0)
                        if cell["status"]=="excluded":
                            self.assertGreater(sum(excess[k] for k in cell["positive_sum_witness"]),0)
                self.assertEqual(last,F(1))
            n+=1
        self.assertEqual(n,576)
    def test_packaged_cli_exact_and_invalid(self):
        exe=[sys.executable,"-B","-I",str(HERE/"orbitjointwindow.py")]
        p=subprocess.run(exe+[str(HERE/"EXAMPLE.json")],capture_output=True,check=True)
        self.assertEqual(p.stdout,(HERE/"EXAMPLE-RESULT.json").read_bytes())
        p=subprocess.run(exe+[str(HERE/"INVALID.json")],capture_output=True)
        self.assertEqual((p.returncode,p.stdout),(2,b""))
