import hashlib,json,subprocess,sys,tempfile,unittest
from decimal import Decimal as D
from pathlib import Path
from tenurelens import HEADER,audit,share

A="il-counties-b25003.dat"

class Tests(unittest.TestCase):
    def test_acs_reference_formula_hand_controls(self):
        r=share(50,100,5,6)
        self.assertEqual((r["renter_share_pct"],r["moe_90_pp"]),("50.000000","4.000000"))
        self.assertEqual(r["moe_method"],"subset-proportion")
    def test_census_negative_radicand_fallback(self):
        r=share(50,100,3,8)
        self.assertEqual((r["moe_method"],r["moe_90_pp"]),("ratio-fallback","5.000000"))
    def test_actual_archive_rows_and_independent_Decimal(self):
        result=audit(A,None)
        self.assertEqual((result["row_count"],result["estimated_rows"]),(22,22))
        raw=Path(A).read_bytes()
        self.assertEqual(result["source_sha256"],hashlib.sha256(raw).hexdigest())
        records={}
        for line in raw.splitlines()[1:]:
            gid,d,dm,_,__,n,m=line.decode().split("|")
            p=D(n)/D(d)
            records[gid]=(100*p,100*(D(m)**2-(p*D(dm))**2).sqrt()/D(d))
        for r in result["rows"]:
            x,y=records[r["geo_id"]]
            self.assertLessEqual(abs(D(r["renter_share_pct"])-x),D(".0000005"))
            self.assertLessEqual(abs(D(r["moe_90_pp"])-y),D(".0000005"))
    def test_actual_Cook_County(self):
        r=audit(A,"0500000US17031")["rows"][0]
        self.assertEqual((r["occupied_estimate"],r["renter_estimate"],r["renter_share_pct"],r["moe_90_pp"]),(2117084,893285,"42.194122","0.562361"))
    def test_clipping_preserves_unclipped_interval(self):
        r=share(1,100,5,5)
        self.assertLess(D(r["lower_unclipped_pct"]),0)
        self.assertEqual(r["display_lower_pct"],"0.000000")
    def test_suppression_and_zero_denom(self):
        p=self.fixture(["0500000US17031|0|1|0|1|0|0","0500000US17043|100|2|90|1|-666666666|2"])
        out=audit(p,None)
        self.assertEqual([r["status"] for r in out["rows"]],["invalid-denominator-or-subset","suppressed-or-unavailable"])
        self.assertEqual(subprocess.run([sys.executable,"tenurelens.py",str(p),"--require-all"],capture_output=True).returncode,1)
    def test_duplicates_and_bad_schema(self):
        line="0500000US17031|100|1|50|1|50|1"
        with self.assertRaisesRegex(ValueError,"duplicate"):audit(self.fixture([line,line]),None)
        bad=self.fixture([line]);bad.write_text(bad.read_text().replace("B25003_E001","random"))
        with self.assertRaisesRegex(ValueError,"columns"):audit(bad,None)
    def test_cli_exact_archive(self):
        self.assertEqual(subprocess.check_output([sys.executable,"tenurelens.py",A,"--require-all"]),Path("EXAMPLE-RESULT.json").read_bytes())
    def fixture(self,rows):
        t=tempfile.TemporaryDirectory();self.addCleanup(t.cleanup)
        f=Path(t.name,"test.dat");f.write_text("|".join(HEADER)+"\n"+"\n".join(rows)+"\n");return f
if __name__=="__main__":unittest.main()
