from fractions import Fraction as F
from itertools import product
from pathlib import Path
import json,subprocess,sys,unittest
from bellcouplingbounds import solve
D=Path(__file__).parent
L=("I","X","Z","Y")
def comps(n,k):
    if k==1:yield (n,);return
    for i in range(n+1):
        for q in comps(n-i,k-1):yield (i,)+q
def enumerate_diag(a,b,i=0):
    if i==4:yield 0;return
    for row in comps(a[i],4):
        if all(x<=y for x,y in zip(row,b)):
            for z in enumerate_diag(a,tuple(y-x for x,y in zip(row,b)),i+1):yield z+row[i]
class Qualification(unittest.TestCase):
    def test_exhaustive_integer_transport(self):
        cases=list(comps(4,4))
        for a,b in product(cases,repeat=2):
            r=solve(dict(left=dict(zip(L,map(lambda x:str(F(x,4)),a))),right=dict(zip(L,map(lambda x:str(F(x,4)),b)))))
            vals=list(enumerate_diag(a,b))
            self.assertEqual(list(map(F,r["identity_interval"])),[F(min(vals),4),F(max(vals),4)])
    def test_golden(self):
        r=solve(json.loads((D/"EXAMPLE.json").read_text()))
        self.assertEqual(r["identity_interval"],["1/4","3/4"])
        self.assertEqual(r["independent_identity"],"7/16")
    def test_extracted_cli(self):
        r=subprocess.run([sys.executable,"-B","-I",str(D/"bellcouplingbounds.py"),str(D/"EXAMPLE.json")],capture_output=True,check=True)
        self.assertEqual(r.stdout,(D/"EXAMPLE-RESULT.json").read_bytes())
