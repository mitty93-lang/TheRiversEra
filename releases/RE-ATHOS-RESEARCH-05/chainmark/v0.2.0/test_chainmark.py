import itertools,json,subprocess,sys,unittest
from fractions import Fraction as F
from pathlib import Path
from chainmark import solve
def sample():return json.loads(Path("example.json").read_text())
class Tests(unittest.TestCase):
    def test_oracle(self):
        x=sample(); x["steps"]=8
        y=solve(x)
        for t in range(9):
            totals=[F(0),F(0)]
            for path in itertools.product(range(2),repeat=t):
                acc=F(1); prev=0
                for dest in path:
                    acc*=F(x["transition"][prev][dest]); prev=dest
                totals[prev]+=acc
            self.assertEqual(y["rows_by_step"][t],[str(p) for p in totals])
    def test_example(self):
        self.assertEqual(solve(sample())["rows_by_step"][-1],["43/64","21/64"])
    def test_absorbing(self):
        x=sample();x["transition"]=[["0","1"],["0","1"]]
        self.assertEqual(solve(x)["rows_by_step"],[["1","0"]]+[["0","1"]]*3)
    def test_zero(self):
        x=sample();x["steps"]=0
        self.assertEqual(solve(x)["rows_by_step"],[["1","0"]])
    def test_rejections(self):
        for field,bad in [("states",["x","x"]),("steps",True),("start",["0","0"]),("start",[1,0]),("transition",[["1","0"]])]:
            x=sample();x[field]=bad
            with self.assertRaises(ValueError):solve(x)
    def test_cli(self):
        p=subprocess.run([sys.executable,"chainmark.py","example.json"],capture_output=True,text=True)
        self.assertEqual((p.returncode,json.loads(p.stdout)["rows_by_step"][-1]),(0,["43/64","21/64"]))
