import json,tempfile,unittest,subprocess,sys
from pathlib import Path
from citegate import review,doi

class Tests(unittest.TestCase):
    def test_exact_sources(self):
        r=review("claims.json",["crossref.json","datacite.json"])
        self.assertEqual([x["status"] for x in r["results"]],["matched","matched"])
        self.assertEqual([x["fields"]["year"]["registry"] for x in r["results"]],[2017,2023])
        self.assertEqual([x["agency"] for x in r["results"]],["datacite","crossref"])
    def test_doi_normalization(self):
        self.assertEqual(doi(" HTTPS://DOI.ORG/10.24432/C5RK5G "),"10.24432/c5rk5g")
        for x in ("https://example.com/10.24432/C5RK5G","10.2/test","10.5555/a b"):
            with self.assertRaises(ValueError): doi(x)
    def test_missing_snapshot(self):
        r=review("claims.json",["crossref.json"])
        self.assertEqual(r["results"][0]["status"],"missing-snapshot")
    def test_wrong_field_and_unused_strict(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t,"claim.json")
            a=json.loads(Path("claims.json").read_text())[:1]
            a[0]["year"]=2021;p.write_text(json.dumps(a))
            r=subprocess.run([sys.executable,"citegate.py",str(p),"crossref.json","datacite.json","--strict"],capture_output=True)
            self.assertEqual(r.returncode,1)
            out=json.loads(r.stdout)
            self.assertEqual(out["results"][0]["fields"]["year"]["status"],"difference")
            self.assertEqual(out["unused_snapshots"],["10.24432/c5rk5g"])
    def test_duplicate_doi(self):
        with self.assertRaises(ValueError): review("claims.json",["crossref.json","crossref.json"])
    def test_duplicate_json_key(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t,"copy.json");p.write_text('{"data":0,"data":1}')
            with self.assertRaisesRegex(ValueError,"duplicate JSON key"):
                review("claims.json",[p])
    def test_lost_metadata_not_match(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t,"copy.json")
            a=json.loads(Path("crossref.json").read_text());a["message"].pop("published");p.write_text(json.dumps(a))
            r=review("claims.json",[p,"datacite.json"])
            self.assertEqual(r["results"][1]["fields"]["year"]["status"],"missing-registry-field")
    def test_cli_exact_report(self):
        self.assertEqual(subprocess.check_output([sys.executable,"citegate.py","claims.json","crossref.json","datacite.json","--strict"]),Path("EXAMPLE-RESULT.json").read_bytes())

if __name__=="__main__": unittest.main()
