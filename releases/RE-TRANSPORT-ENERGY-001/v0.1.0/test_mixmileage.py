import csv,json,subprocess,sys,tempfile,unittest
from decimal import Decimal as D
from fractions import Fraction as F
from pathlib import Path
from mixmileage import HEAD,label_review,mixed,run,scenario

P="epa-corolla-2020.csv"

class Tests(unittest.TestCase):
    def test_EPA_harmonic_example(self):
        self.assertEqual(mixed(F(20),F(30),F(".5")),24)
        s=scenario(F(20),F(30),F(".5"),F(120))
        self.assertEqual(s["total_us_gallons"],"5.000000")
        self.assertEqual(s["arithmetic_mpg_not_valid"],"25.000000")
    def test_label_fixture_from_published_guide(self):
        with open(P,newline="") as f:r=list(csv.DictReader(f))
        self.assertEqual([(int(x["city_us_mpg"]),int(x["highway_us_mpg"]),int(x["published_combined_us_mpg"])) for x in r],
                         [(30,38,33),(29,39,33),(31,40,34),(29,36,32)])
        a=run(P,F(".7"),F(1000))
        self.assertEqual(a["label_review_count"],0)
        for x,q in zip(r,a["vehicles"]):
            expected=D(700)/D(x["city_us_mpg"])+D(300)/D(x["highway_us_mpg"])
            self.assertAlmostEqual(D(q["scenario"]["total_us_gallons"]),expected,places=6)
    def test_combined_label_rounding_not_false_defect(self):
        q=label_review(F(30),F(38),F(33))
        self.assertTrue(q["consistent_with_rounding"])
        self.assertFalse(label_review(F(30),F(38),F(28))["consistent_with_rounding"])
    def test_pure_city_and_highway_endpoints(self):
        self.assertEqual(scenario(F(30),F(40),F(1),F(120))["mixed_us_mpg"],"30.000000")
        self.assertEqual(scenario(F(30),F(40),F(0),F(120))["mixed_us_mpg"],"40.000000")
    def test_unit_conversion_from_terms(self):
        a=scenario(F(25),F(25),F(".7"),F(100))
        expected=D("3.785411784")*4/D("1.609344")
        self.assertAlmostEqual(D(a["litres_per_100_km"]),expected,places=6)
    def test_electric_and_duplicate_configuration_refused(self):
        p=self.fixture(["a,label,electric,90,110,100"])
        with self.assertRaisesRegex(ValueError,"single-fuel"):run(p,F(".5"),F(100))
        p=self.fixture(["a,label,gasoline,30,40,34"]*2)
        with self.assertRaisesRegex(ValueError,"duplicate"):run(p,F(".5"),F(100))
    def test_label_consistency_strict_exit(self):
        p=self.fixture(["a,label,gasoline,30,40,65"])
        a=subprocess.run([sys.executable,"mixmileage.py",str(p),"--require-label-consistency"],capture_output=True)
        self.assertEqual(a.returncode,1)
        self.assertEqual(json.loads(a.stdout)["label_review_count"],1)
    def test_cli_exact_archive(self):
        args=[sys.executable,"mixmileage.py",P,"--city-fraction","0.70","--miles","1000","--require-label-consistency"]
        self.assertEqual(subprocess.check_output(args),Path("EXAMPLE-RESULT.json").read_bytes())
    def fixture(self,rows):
        t=tempfile.TemporaryDirectory();self.addCleanup(t.cleanup)
        p=Path(t.name,"probe.csv");p.write_text(",".join(HEAD)+"\n"+"\n".join(rows)+"\n");return p
if __name__=="__main__":unittest.main()
