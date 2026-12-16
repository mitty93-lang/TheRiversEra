from fractions import Fraction as F
from itertools import permutations,product
from pathlib import Path
import json
import subprocess
import sys
import unittest

from tetherfront import solve

HERE=Path(__file__).resolve().parent

def reference(chains,force):
    keys=[(i+1,j+1) for i,row in enumerate(chains) for j in range(len(row))]
    all_=set()
    count=0
    for order in permutations(keys):
        idx={k:i for i,k in enumerate(order)}
        if not all(idx[c,j]<idx[c,j+1] for c,j in keys if j<len(chains[c-1])):
            continue
        count+=1
        f,m=F(force),F(0)
        for i,j in order:
            g,w,p=map(F,chains[i-1][j-1])
            f+=p
            add=f*w
            m+=add
            f+=g*add
        all_.add((f,m,order))
    by={}
    for f,m,order in all_:
        by[f,m]=min(order,by.get((f,m),order))
    result=[(f,m,order) for (f,m),order in by.items() if not any(
           g<=f and n<=m and (g<f or n<m) for g,n in by)]
    return sorted(result),count

def p(row):
    return F(row["terminal_force"]),F(row["mass"]),tuple(map(tuple,row["order"]))

class Frontier(unittest.TestCase):
    def test_full_frontier_matches_exhaustive_orders(self):
        count=0
        for grid in product((-1,0,2),repeat=5):
            rows=[[g,w,n] for g,w,n in zip(grid,("1/4","1/3","1/2","1/4","1/3"),(1,2,0,1,3))]
            chains=[rows[:2],rows[2:4],rows[4:]]
            ref,nn=reference(chains,"5/3")
            count+=nn
            cap=ref[len(ref)//2][0]
            # This model has rational input bounds; the enumerated thresholds fit them.
            out=solve(dict(initial_force="5/3",terminal_force_cap=str(cap),chains=chains))
            self.assertEqual(ref,list(map(p,out["frontier"])))
            self.assertEqual(min((x for x in ref if x[0]<=cap),key=lambda s:(s[1],s[0],s[2])),
                             p(out["minimum_mass_within_cap"]))
        self.assertEqual(7290,count)

    def test_force_limit_changes_best_order(self):
        a=json.loads((HERE/"EXAMPLE.json").read_text())
        got=solve(a)
        self.assertEqual([(F(7,2),F(11,8)),(F(15,4),F(5,4))],[p(x)[:2] for x in got["frontier"]])
        self.assertEqual([(2,1),(1,1)],list(p(got["minimum_mass_within_cap"])[2]))
        a["terminal_force_cap"]=None
        self.assertEqual(F(5,4),p(solve(a)["minimum_mass_within_cap"])[1])
        a["terminal_force_cap"]=3
        self.assertIsNone(solve(a)["minimum_mass_within_cap"])

    def test_zero_load_matches_order_invariant_terminal_force(self):
        s=dict(initial_force=1,terminal_force_cap=None,chains=[[[5,"1/20",0],[-10,"1/20",0]],[[1,"1/20",0]]])
        out=solve(s)
        self.assertEqual(1,len(out["frontier"]))
        self.assertEqual((F(21,32),F(23,160)),p(out["minimum_mass_within_cap"])[:2])

    def test_finite_budget(self):
        with self.assertRaisesRegex(ValueError,"grid exceeds"):
            solve(dict(initial_force=1,terminal_force_cap=None,chains=[[[0,1,0]]*4]*5))

    def test_actual_cli(self):
        result=subprocess.run([sys.executable,"-I","-B",str(HERE/"tetherfront.py"),str(HERE/"EXAMPLE.json")],
                              capture_output=True)
        self.assertEqual(0,result.returncode)
        self.assertEqual((HERE/"EXAMPLE-RESULT.json").read_bytes(),result.stdout)

    def test_invalid_cli(self):
        result=subprocess.run([sys.executable,"-I","-B",str(HERE/"tetherfront.py"),str(HERE/"INVALID.json")],
                              capture_output=True)
        self.assertEqual(2,result.returncode)
        self.assertIn(b"nonnegative point loads",result.stderr)
