import csv,json,subprocess,sys,tempfile,unittest
from pathlib import Path
from fractions import Fraction as F
from degreebill import compile_weather
HEADER="STATION,DATE,TMAX,TMAX_ATTRIBUTES,TMIN,TMIN_ATTRIBUTES\n"
BILL="bill_id,start,end_exclusive\n"

class Tests(unittest.TestCase):
    def assess(self,weather,bills,base=65):
        with tempfile.TemporaryDirectory() as d:
            w,b=Path(d,"w"),Path(d,"b")
            w.write_text(HEADER+weather)
            b.write_text(BILL+bills)
            return compile_weather(w,b,F(base))
    def test_eia_hand_controls(self):
        r=self.assess('X,2024-01-01,90,",,W",66,",,W"\nX,2024-01-02,33,",,W",25,",,W"\n',"test,2024-01-01,2024-01-03\n")
        self.assertEqual([r["bills"][0][i+"_degree_days_F"] for i in ("heating","cooling")],["36","13"])
        self.assertEqual(r["bills"][0]["usable_days"],2)
    def test_noaa_independent_reference(self):
        # Independent doubled-integer accumulation avoids importing the production calculation.
        with open("noaa-central-park-2024.csv",newline="") as f:
            entries=list(csv.DictReader(f))
        self.assertEqual(len(entries),366)
        out=compile_weather("noaa-central-park-2024.csv","example-bills.csv",F(65))
        for b in out["bills"]:
            vals=[int(x["TMIN"])+int(x["TMAX"]) for x in entries if b["start"]<=x["DATE"]<b["end_exclusive"]]
            self.assertEqual(len(vals),b["usable_days"])
            self.assertEqual(F(b["heating_degree_days_F"]),F(sum(130-x for x in vals if x<130),2))
            self.assertEqual(F(b["cooling_degree_days_F"]),F(sum(x-130 for x in vals if x>130),2))
    def test_missing_and_quality(self):
        r=self.assess('X,2024-01-01,50,",,W",40,",,W"\nX,2024-01-02,50,",X,W",40,",,W"\n',"test,2024-01-01,2024-01-04\n")["bills"][0]
        self.assertIsNone(r["heating_degree_days_F"])
        self.assertEqual(r["observed_only_heating_degree_days_F"],"20")
        self.assertEqual([x["reason"] for x in r["exceptions"]],["quality-flag-or-unknown","station-date-absent"])
    def test_duplicate_overlap_bad_dates(self):
        row='X,2024-01-01,50,",,W",40,",,W"\n'
        for w,b in [(row+row,"a,2024-01-01,2024-01-02\n"),(row,"a,2024-01-01,2024-01-03\nb,2024-01-02,2024-01-04\n"),(row,"a,20240101,2024-01-02\n")]:
            with self.assertRaises(ValueError): self.assess(w,b)
    def test_configurable_base_and_boundaries(self):
        row='X,2024-02-29,70,",,W",60,",,W"\n'
        out=self.assess(row,"a,2024-02-29,2024-03-01\n",base=60)
        self.assertEqual(out["bills"][0]["cooling_degree_days_F"],"5")
    def test_cli_strict_returns_json_and_nonzero(self):
        with tempfile.TemporaryDirectory() as d:
            b=Path(d,"bill.csv");b.write_text(BILL+"tooearly,1901-01-01,1901-01-02\n")
            r=subprocess.run([sys.executable,"degreebill.py","noaa-central-park-2024.csv",str(b),"--require-complete"],capture_output=True)
            self.assertEqual(r.returncode,1)
            self.assertEqual(json.loads(r.stdout)["bills"][0]["status"],"incomplete")
    def test_cli_matches_archived_result(self):
        r=subprocess.check_output([sys.executable,"degreebill.py","noaa-central-park-2024.csv","example-bills.csv","--require-complete"])
        self.assertEqual(r,Path("EXAMPLE-RESULT.json").read_bytes())

if __name__=="__main__": unittest.main()
