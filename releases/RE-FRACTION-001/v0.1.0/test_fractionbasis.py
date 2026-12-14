from fractions import Fraction as F
import itertools,json,subprocess,sys,unittest
from fractionbasis import report,value

class Tests(unittest.TestCase):
    def test_manual_amount(self):
        r=report([("a",F(2),F(10)),("b",F(1),F(40))],"amount")
        self.assertEqual(r["mean_molar_mass_exact_g_mol"],"20")
        self.assertEqual(r["components"][0],{"label":"a","amount_fraction_exact":"2/3","mass_fraction_exact":"1/3"})
    def test_independent_mass_ratios(self):
        for a,b,m,n in itertools.product(range(1,5),repeat=4):
            r=report([("a",F(a*m),F(m)),("b",F(b*n),F(n))],"mass")
            self.assertEqual(F(r["components"][0]["amount_fraction_exact"]),F(a,a+b))
            self.assertEqual(F(r["mean_molar_mass_exact_g_mol"]),F(a*m+b*n,a+b))
    def test_conservation_zero(self):
        r=report([("a",F(3),F(10)),("b",F(0),F(40))],"mass")
        for key in ("amount_fraction_exact","mass_fraction_exact"):
            self.assertEqual(sum(F(x[key]) for x in r["components"]),1)
    def test_bad_input(self):
        for rows in ([("a",F(0),F(10))],[("a",F(2),F(0))],[("a",F(2),F(1)),("a",F(3),F(3))]):
            with self.assertRaises(ValueError):report(rows,"mass")
        with self.assertRaises(ValueError):value("1e90")
    def test_cli(self):
        q=json.loads(subprocess.check_output([sys.executable,"-B","fractionbasis.py","--basis","amount","A:2:10","B:1:40"]))
        self.assertEqual(q["mean_molar_mass_exact_g_mol"],"20")
