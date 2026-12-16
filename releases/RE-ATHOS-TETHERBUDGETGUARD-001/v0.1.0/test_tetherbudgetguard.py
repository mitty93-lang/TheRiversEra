from fractions import Fraction as F
from itertools import permutations,product
from pathlib import Path
import json
import subprocess
import sys
import unittest

from tetherbudgetguard import solve

HERE=Path(__file__).resolve().parent

def forward(rows,f,extra):
    m=F(0)
    for row,shock in zip(rows,extra):
        g,w,p,_=map(F,row)
        f+=p+shock
        dm=w*f
        m+=dm
        f+=g*dm
    return f,m

def oracle(chains,initial,budget):
    keys=[(i,j) for i,chain in enumerate(chains) for j in range(len(chain))]
    results={}
    calls=0
    for order in permutations(keys):
        pos={key:i for i,key in enumerate(order)}
        if any(pos[c,j-1]>pos[c,j] for c,j in keys if j):
            continue
        rows=[chains[c][j] for c,j in order]
        vals=[]
        for grid in product(*(range(int(F(row[3])*2)+1) for row in rows)):
            if sum(grid)>2*budget:continue
            calls+=1
            vals.append(forward(rows,initial,[F(x,2) for x in grid]))
        key=(max(x[0] for x in vals),max(x[1] for x in vals))
        results[key]=min(order,results.get(key,order))
    return sorted((f,m,order) for (f,m),order in results.items() if not any(
        a<=f and b<=m and (a<f or b<m) for a,b in results)),calls

def compare(rows):
    return [(F(x["worst_terminal_force"]),F(x["worst_mass"]),
             tuple((i-1,j-1) for i,j in x["order"])) for x in rows]

class BudgetGuard(unittest.TestCase):
    def test_independent_exhaustive_load_allocations_and_chains(self):
        count=0
        for g0,g1,g2 in product((-1,0,2),repeat=3):
            a=[[g0,"1/5",0,1],[g1,"1/2",1,"1/2"]]
            b=[[g2,"1/3",1,"3/2"],[g0,"1/4",0,"1/2"]]
            for budget in (F(0),F(3,2),F(5,2)):
                spec={"initial_force":2,"budget":str(budget),"terminal_force_cap":None,"chains":[a,b]}
                expect,calls=oracle([a,b],F(2),budget)
                count+=calls
                out=solve(spec)
                self.assertEqual(expect,compare(out["frontier"]))
                for row in out["frontier"]:
                    steps=[[a,b][i-1][j-1] for i,j in row["order"]]
                    x,y=[[F(v) for v in row[k]] for k in ("terminal_force_witness","mass_witness")]
                    self.assertLessEqual(sum(x),budget)
                    self.assertLessEqual(sum(y),budget)
                    self.assertEqual(F(row["worst_terminal_force"]),forward(steps,F(2),x)[0])
                    self.assertEqual(F(row["worst_mass"]),forward(steps,F(2),y)[1])
        self.assertEqual(11016,count)

    def test_force_cap_selects_different_robust_order(self):
        s=json.loads((HERE/"EXAMPLE.json").read_text())
        got=solve(s)["minimum_worst_mass_within_force_cap"]
        self.assertEqual(("19/4","31/16"),(got["worst_terminal_force"],got["worst_mass"]))
        s["terminal_force_cap"]=None
        self.assertEqual("7/4",solve(s)["minimum_worst_mass_within_force_cap"]["worst_mass"])
        s["terminal_force_cap"]=4
        self.assertIsNone(solve(s)["minimum_worst_mass_within_force_cap"])

    def test_zero_budget_recovers_tetherfront(self):
        s=json.loads((HERE/"EXAMPLE.json").read_text())|{"budget":0}
        self.assertEqual([(F(7,2),F(11,8)),(F(15,4),F(5,4))],
                         [x[:2] for x in compare(solve(s)["frontier"])])

    def test_actual_cli_and_input_rejection(self):
        for f,rc in (("EXAMPLE.json",0),("INVALID.json",2)):
            p=subprocess.run([sys.executable,"-I","-B",str(HERE/"tetherbudgetguard.py"),str(HERE/f)],capture_output=True)
            self.assertEqual(rc,p.returncode,p.stderr)
            if not rc:self.assertEqual((HERE/"EXAMPLE-RESULT.json").read_bytes(),p.stdout)
            else:self.assertIn(b"invalid force/budget",p.stderr)

    def test_large_enumeration_fails_closed(self):
        with self.assertRaisesRegex(ValueError,"order budget"):
            solve({"initial_force":1,"budget":0,"terminal_force_cap":None,"chains":[[[0,1,0,0]]*2]*5})
