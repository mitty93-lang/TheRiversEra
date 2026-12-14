import hashlib,json,subprocess,sys,tempfile,unittest
from decimal import Decimal
from pathlib import Path
from constantlock import lock,review,table
A="codata-2018.txt";B="codata-2022.txt";L="example-lock.json"

class Tests(unittest.TestCase):
    def test_official_fixture_whole_table(self):
        iy,idy,x=table(A);jy,jdy,y=table(B)
        self.assertEqual((iy,jy),(2018,2022))
        self.assertGreaterEqual(min(len(x),len(y)),350)
        for p,r,d in ((A,x,idy),(B,y,jdy)):
            b=Path(p).read_bytes()
            self.assertEqual(d,hashlib.sha256(b).hexdigest())
            rows=b.decode().splitlines()
            self.assertEqual(len(r),sum(bool(l.strip()) for l in rows[11:]))
    def test_exact_reference_values(self):
        _,_,a=table(B)
        self.assertEqual(a["Planck constant"],{"value":"6.62607015E-34","uncertainty":None,
                        "exact_definition":True,"printed_truncated":False,"unit":"J Hz^-1"})
        self.assertEqual(Decimal(a["speed of light in vacuum"]["value"]),Decimal(299792458))
        self.assertTrue(a["molar gas constant"]["printed_truncated"])
    def test_scientific_revision_deltas(self):
        r=review(L,B)
        self.assertEqual(r["review_count"],2)
        q={x["quantity"]:x for x in r["quantities"]}
        self.assertEqual(q["electron mass"]["printed_value_delta"],"1.24E-39")
        self.assertEqual(q["fine-structure constant"]["printed_value_delta"],"-5E-12")
        self.assertFalse(r["whole_source_matches"])
    def test_same_vintage_same_bytes(self):
        r=review(L,A)
        self.assertTrue(r["whole_source_matches"])
        self.assertEqual(r["review_count"],0)
    def test_missing_requested_quantity_and_duplicate_refused(self):
        for n in (["not a quantity"],["Planck constant"]*2):
            with self.assertRaises(ValueError):lock(A,n)
    def test_unit_and_truncation_change_not_numeric_delta(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d,"fake");s=Path(B).read_text()
            s=s.replace("6.626 070 15 e-34","6.626 070 15... e-34")
            p.write_text(s)
            r=review(L,p);q=next(x for x in r["quantities"] if x["quantity"]=="Planck constant")
            self.assertIn("printed_truncated",q["changed_fields"]);self.assertIsNone(q["printed_value_delta"])
    def test_duplicate_lock_json_refused(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d,"fake");p.write_text('{"schema":"one","schema":"two"}')
            with self.assertRaisesRegex(ValueError,"duplicate"):review(p,B)
    def test_exact_public_CLI_and_strict_modes(self):
        cmd=[sys.executable,"constantlock.py","audit",L]
        self.assertEqual(subprocess.check_output(cmd+[B]),Path("EXAMPLE-RESULT.json").read_bytes())
        self.assertEqual(subprocess.run(cmd+[B,"--require-pins"],capture_output=True).returncode,1)
        self.assertEqual(subprocess.run(cmd+[A,"--require-source"],capture_output=True).returncode,0)
if __name__=="__main__":unittest.main()
