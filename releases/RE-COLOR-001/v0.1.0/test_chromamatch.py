# SPDX-License-Identifier: MIT
import csv,io,itertools,json,math,subprocess,sys,unittest
from chromamatch import difference,report,HEADER

# Numerical benchmark facts: Sharma, Wu and Dalal (2005), table 1.
CASES=[
 ((50,2.6772,-79.7751),(50,0,-82.7485),2.0425),
 ((50,3.1571,-77.2803),(50,0,-82.7485),2.8615),
 ((50,2.8361,-74.02),(50,0,-82.7485),3.4412),
 ((50,-1.3802,-84.2814),(50,0,-82.7485),1.),
 ((50,0,0),(50,-1,2),2.3669),
 ((50,2.49,-.001),(50,-2.49,.0009),7.1792),
 ((50,2.49,-.001),(50,-2.49,.001),7.1792),
 ((50,2.49,-.001),(50,-2.49,.0011),7.2195),
 ((50,-.001,2.49),(50,.0009,-2.49),4.8045),
 ((50,-.001,2.49),(50,.0011,-2.49),4.7461),
 ((60.2574,-34.0099,36.2677),(60.4626,-34.1751,39.4387),1.2644),
 ((6.7747,-.2908,-2.4247),(5.8714,-.0985,-2.2286),.6377),
]
def table(s,k=None):
    return report(csv.DictReader(io.StringIO(",".join(HEADER)+"\n"+s)),k)

class ColorTests(unittest.TestCase):
    def test_published_benchmarks(self):
        for a,b,w in CASES:
            with self.subTest(a=a,b=b): self.assertAlmostEqual(difference(a,b),w,places=4)
    def test_symmetry_across_branches(self):
        for a,b,_ in CASES:
            self.assertAlmostEqual(difference(a,b),difference(b,a),places=12)
    def test_identical(self):
        for v in ((0,0,0),(100,0,0),(50,50,-75)):
            self.assertEqual(difference(v,v),0.)
    def test_neutral_lightness_oracle(self):
        for a,b in itertools.product((0,30,40,50,60,90,100),repeat=2):
            p=(a+b)/2-50
            oracle=abs(a-b)*math.sqrt(20+p*p)/(math.sqrt(20+p*p)+.015*p*p)
            self.assertAlmostEqual(difference((a,0,0),(b,0,0)),oracle,places=12)
    def test_circular_hue_continuity(self):
        self.assertLess(difference((50,1,-.00001),(50,1,.00001)),.001)
    def test_declared_limit_only(self):
        s="a,D65,D65,50,0,0,50,0,0\n"
        self.assertTrue(table(s,0)["pairs"][0]["within_declared_delta_E_00_limit"])
        self.assertNotIn("within_declared_delta_E_00_limit",table(s)["pairs"][0])
    def test_mismatched_conditions(self):
        with self.assertRaises(ValueError): table("a,D65,D50,50,0,0,50,0,0\n")
    def test_nonfinite_and_out_of_range(self):
        for v in [(101,0,0),(50,float("nan"),0),(50,0,201),(-1,0,0)]:
            with self.assertRaises(ValueError): difference(v,(50,0,0))
    def test_bad_rows(self):
        for s in ("","a,D65,D65,50,0,0,50,0\n","a,D65,D65,50,0,0,50,0,0\na,D65,D65,50,0,0,50,0,0\n"):
            with self.assertRaises(ValueError): table(s)
    def test_cli(self):
        p=[sys.executable,"-B","chromamatch.py","example.csv","--limit"]
        rows=json.loads(subprocess.check_output(p+["2.5"]))["pairs"]
        self.assertEqual([x["within_declared_delta_E_00_limit"] for x in rows],[True,False,False])
        r=subprocess.run(p+["nan"],capture_output=True)
        self.assertEqual(r.returncode,2)
        self.assertFalse(r.stdout)
