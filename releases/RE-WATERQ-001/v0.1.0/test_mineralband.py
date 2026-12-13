# SPDX-License-Identifier: MIT
import csv,io,itertools,json,subprocess,sys,unittest
from decimal import Decimal as D
from mineralband import calculate,band,observation,tabulate,HEADER

class MineralTests(unittest.TestCase):
    def test_usgs_coefficients(self):
        a=calculate("a","40","24")["hardness"]
        self.assertEqual(a["minimum"],"198.712")
        self.assertEqual(a["minimum"],a["maximum"])
    def test_independent_molar_mass_check(self):
        a=calculate("a","40.08","24.312")["hardness"]
        self.assertLess(abs(D(a["minimum"])-2*D("100.09")),D("0.02"))
    def test_unrounded_classes(self):
        for v,k in [("0",0),("60",0),("60.001",1),("120",1),("120.001",2),("180",2),("180.001",3)]:
            self.assertEqual(band(D(v)),k)
    def test_censored_crossing(self):
        a=calculate("a","23","<5","60")
        self.assertEqual(a["possible_classes"],("soft","moderately hard"))
        self.assertEqual(a["hardness"],{"minimum":"57.431","maximum":"78.021","maximum_excluded":True})
        self.assertEqual(a["carbonate_hardness"]["maximum"],"60")
        self.assertFalse(a["carbonate_hardness"]["maximum_excluded"])
    def test_exact_components_conserve(self):
        for k in ("0","40","120","300"):
            a=calculate("a","40","24",k)
            self.assertEqual(sum(D(a[n]["minimum"]) for n in ("carbonate_hardness","noncarbonate_hardness")),D("198.712"))
    def test_censored_endpoints_with_grid(self):
        a=calculate("a","<20","<10","30")
        for c,m in itertools.product(range(20),range(10)):
            b=calculate("b",str(c),str(m),"30")
            for k in ("hardness","carbonate_hardness","noncarbonate_hardness"):
                x=D(b[k]["maximum"])
                self.assertGreaterEqual(x,D(a[k]["minimum"]))
                self.assertTrue(x < D(a[k]["maximum"]) if a[k]["maximum_excluded"] else x <= D(a[k]["maximum"]))
    def test_saturated_components(self):
        a=calculate("a","<4","<2","20")
        self.assertEqual(D(a["noncarbonate_hardness"]["maximum"]),0)
        self.assertFalse(a["noncarbonate_hardness"]["maximum_excluded"])
        self.assertTrue(a["carbonate_hardness"]["maximum_excluded"])
    def test_invalid_concentrations(self):
        for v in ("","-1","NaN","<0","2 ppm","1e-2"):
            with self.assertRaises(ValueError): observation(v)
        with self.assertRaises(ValueError): calculate("a","1","2","<5")
    def test_invalid_rows(self):
        for v in ("","a,1,2\n","a,1,2,,extra\n","a,1,2,\na,2,3,\n"):
            with self.assertRaises(ValueError):
                tabulate(csv.DictReader(io.StringIO(",".join(HEADER)+"\n"+v)))
    def test_cli(self):
        p=[sys.executable,"-B","mineralband.py"]
        r=json.loads(subprocess.check_output(p+["example.csv"]))
        self.assertEqual(len(r["samples"]),3)
        self.assertEqual(r["samples"][1]["possible_classes"],["soft","moderately hard"])
        err=subprocess.run(p+["nonexistent.csv"],capture_output=True)
        self.assertEqual(err.returncode,2)
        self.assertFalse(err.stdout)
