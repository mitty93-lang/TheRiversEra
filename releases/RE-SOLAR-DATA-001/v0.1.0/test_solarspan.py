import json,subprocess,sys,tempfile,unittest
from decimal import Decimal as D
from fractions import Fraction as F
from pathlib import Path
from solarspan import SERIES,audit

H="atlanta-hourly.json";R="atlanta-daily.json"

class Tests(unittest.TestCase):
    def test_real_nasa_overlapping_products(self):
        a=audit(H,R,F(".003"));self.assertEqual(a["matched_days"],7)
        self.assertEqual(a["range_total_kwh_m2"],"50.830210")
        h=json.loads(Path(H).read_bytes(),parse_float=D)["properties"]["parameter"][SERIES]
        k=json.loads(Path(R).read_bytes(),parse_float=D)["properties"]["parameter"][SERIES]
        for v in a["daily"]:
            date=v["date_utc"].replace("-","")
            vals=[h[date+format(i,"02d")] for i in range(24)]
            self.assertEqual(D(v["daily_from_hourly_kwh_m2"]),sum(vals)/1000)
            self.assertEqual(D(v["delta_kwh_m2"]),sum(vals)/1000-k[date])
        self.assertEqual(sum(x["accepted_hours"] for x in a["daily"]),168)
    def test_missing_hour_refuses_complete_day(self):
        a,b=self.mutate(lambda x:x["properties"]["parameter"][SERIES].pop("2024061700"))
        r=audit(a,b,F(".003"))
        self.assertEqual(r["daily"][0]["status"],"hourly-incomplete")
        self.assertEqual(r["daily"][0]["missing_hours_utc"],[0])
        self.assertIsNone(r["range_total_kwh_m2"])
    def test_fill_distinct_from_zero(self):
        a,b=self.mutate(lambda x:x["properties"]["parameter"][SERIES].update({"2024061701":-999}))
        r=audit(a,b,F(".003"))
        self.assertEqual(r["daily"][0]["missing_hours_utc"],[1])
        self.assertEqual(r["daily"][0]["partial_hourly_kwh_m2"],"7.149590")
    def test_timezone_and_position_mismatch(self):
        a,b=self.mutate(lambda x:x["header"].update(time_standard="LST"))
        with self.assertRaisesRegex(ValueError,"UTC"):audit(a,b,F(".003"))
        a,b=self.mutate(lambda x:x["geometry"]["coordinates"].__setitem__(0,-84))
        with self.assertRaisesRegex(ValueError,"same location"):audit(a,b,F(".003"))
    def test_daily_missing_and_mismatch(self):
        a,b=self.mutate(None,lambda x:(x["properties"]["parameter"][SERIES].pop("20240617"),x["properties"]["parameter"][SERIES].update({"20240618":5})))
        r=audit(a,b,F(".003"))
        self.assertEqual([x["status"] for x in r["daily"][:2]],["daily-missing","mismatch"])
    def test_wrong_hourly_unit(self):
        a,b=self.mutate(lambda x:x["parameters"][SERIES].update(units="W/m2"))
        with self.assertRaisesRegex(ValueError,"unit"):audit(a,b,F(".003"))
    def test_duplicate_key_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d,"dup.json");p.write_text('{"type":1,"type":2}')
            with self.assertRaisesRegex(ValueError,"duplicate"):audit(p,R,F(".003"))
    def test_cli_fixture_and_strict_output(self):
        args=[sys.executable,"solarspan.py",H,R]
        self.assertEqual(subprocess.check_output(args+["--require-match"]),Path("EXAMPLE-RESULT.json").read_bytes())
        r=subprocess.run(args+["--require-match","--tolerance-kwh-m2","0"],capture_output=True)
        self.assertEqual(r.returncode,1); self.assertIsNone(json.loads(r.stdout)["range_total_kwh_m2"])
    def mutate(self,h=None,r=None):
        t=tempfile.TemporaryDirectory();self.addCleanup(t.cleanup)
        a,b=[Path(t.name,n) for n in (H,R)]
        for f,target,fn in [(H,a,h),(R,b,r)]:
            o=json.loads(Path(f).read_bytes())
            if fn:fn(o)
            target.write_text(json.dumps(o))
        return a,b
if __name__=="__main__":unittest.main()
