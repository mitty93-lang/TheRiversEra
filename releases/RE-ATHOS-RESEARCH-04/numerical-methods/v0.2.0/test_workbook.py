import unittest,json,sys,subprocess
from fractions import Fraction as F
from pathlib import Path
from numerical_workbook import execute,study
D=Path(__file__).parent
class Workbook(unittest.TestCase):
    def test_quartic_closed_form(self):
        for n in (2,4,8,16,32):
            r=study(dict(coefficients=[0,0,0,0,1],start=0,end=1,panels=[n,n*2,n*4],relative_slack="1/2"))
            for row in r["levels"]:
                h=F(row["h"])
                self.assertEqual(F(row["linear_error"]),h*h/3-h**4/30)
                self.assertEqual(F(row["mixed_error"]),2*h**4/15)
            self.assertEqual(r["convergence"]["mixed"]["status"],"pass")
    def test_exact_cubic(self):
        for a in range(-2,3):
            for b in range(a+1,a+4):
                r=study(dict(coefficients=[3,2,-1,2],start=a,end=b,panels=[2,4,8],relative_slack="1/2"))
                self.assertTrue(all(x["mixed_error"]=="0" for x in r["levels"]))
                self.assertEqual(F(r["reference"]),F(3*(b-a)+(b*b-a*a))+F(a**3-b**3,3)+F(b**4-a**4,2))
    def test_bad_panels(self):
        for p in ([2,2,4],[2,3,4],[2,4],[],[2,4,1000]):
            with self.assertRaises(ValueError):study(dict(coefficients=[1],start=0,end=1,panels=p,relative_slack=0))
    def test_invalid_study(self):
        for extra in ({"start":1},{"coefficients":[1.1]},{"relative_slack":1},{"end":0}):
            with self.assertRaises(ValueError):study(dict(dict(coefficients=[1],start=0,end=1,panels=[2,4,8],relative_slack=0),**extra))
    def test_cli(self):
        got=subprocess.check_output([sys.executable,str(D/"numerical_workbook.py"),str(D/"workbook-example.json")])
        self.assertEqual(json.loads(got),json.loads((D/"WORKBOOK-EXPECTED.json").read_text()))
        self.assertEqual(len(json.loads(got)["sampled"]),1)
    def test_empty(self):
        with self.assertRaises(ValueError):execute({"sampled":[],"refinement":[],"polynomial_studies":[]})
if __name__=="__main__":unittest.main()
