# SPDX-License-Identifier: MIT
from collections import Counter
import csv,io,itertools,json,math,subprocess,sys,unittest
from ecocount import expected,parse,summarize

HEADER="sample,taxon,count\n"
def counts(s):
    return parse(csv.DictReader(io.StringIO(HEADER+s)))

class EcologyTests(unittest.TestCase):
    def test_hill_independent_uniform_control(self):
        for k in (1,2,8,30):
            a=summarize({"uniform":(9,)*k})["samples"][0]
            self.assertEqual(float(a["hill_q1"]),k)
            self.assertEqual(float(a["hill_q2"]),k)
            self.assertEqual(a["hill_q0"],k)
    def test_shannon_and_simpson_closed_form(self):
        a=summarize({"skew":(3,1)})["samples"][0]
        self.assertAlmostEqual(float(a["hill_q1"]),4/3**.75,places=9)
        self.assertEqual(float(a["hill_q2"]),1.6)
    def test_sample_depth_identities(self):
        a=summarize({"s":(3,2,1)},[0,1,6])["samples"][0]
        self.assertEqual([float(x["expected_taxa"]) for x in a["rarefied_richness"]],[0.,1.,3.])
    def test_exact_enumeration_small_collections(self):
        for abund in [(2,2),(3,1),(3,2,1),(1,1,1,1),(5,4,2)]:
            population=[i for i,k in enumerate(abund) for _ in range(k)]
            n=len(population)
            for m in range(n+1):
                mean=sum(len(set(a)) for a in itertools.combinations(population,m))/math.comb(n,m)
                self.assertAlmostEqual(expected(n,Counter(abund),m),mean,places=13)
    def test_independent_binomial_coefficients(self):
        n,k=199,8
        for m in (1,5,23,100,195):
            probability=1-math.comb(n-k,m)/math.comb(n,m)
            self.assertAlmostEqual(expected(n,{k:1},m),probability,places=14)
    def test_scaling_invariance_and_monotonicity(self):
        a,b=summarize({"a":(4,3,1),"b":(40,30,10)},[0,1,2,3])["samples"]
        for k in ("hill_q0","hill_q1","hill_q2"):
            self.assertEqual(a[k],b[k])
        self.assertGreaterEqual(a["hill_q0"],float(a["hill_q1"]))
        self.assertGreaterEqual(float(a["hill_q1"]),float(a["hill_q2"]))
        for r in (a,b):
            d=[float(x["expected_taxa"]) for x in r["rarefied_richness"]]
            self.assertEqual(d,sorted(d))
    def test_strict_depth_bounds(self):
        for m in ([-1],[5],[2,2],list(range(17))):
            with self.assertRaises(ValueError): summarize({"s":(2,2)},m)
    def test_invalid_and_zero_rows(self):
        self.assertEqual(counts("x,o,0\nx,p,3\n"),{"x":(3,)})
        with self.assertRaises(ValueError): summarize(counts("x,o,0\n"))
        for s in ("","x,o,-1\n","x,,1\n","x,o,1\nx,o,2\n","x,o,2,extra\n"):
            with self.assertRaises(ValueError): counts(s)
    def test_work_bound(self):
        with self.assertRaises(ValueError):
            summarize({"huge":(10_000_000,10_000_000)},[9_000_000])
    def test_cli(self):
        p=[sys.executable,"-B","ecocount.py","example.csv","--depth"]
        r=json.loads(subprocess.check_output(p+["2","4"]))
        self.assertEqual(float(r["samples"][0]["rarefied_richness"][0]["expected_taxa"]),1.6666666667)
        self.assertEqual(float(r["samples"][1]["rarefied_richness"][0]["expected_taxa"]),1.5)
        err=subprocess.run(p+["5"],capture_output=True)
        self.assertEqual(err.returncode,2)
        self.assertFalse(err.stdout)
