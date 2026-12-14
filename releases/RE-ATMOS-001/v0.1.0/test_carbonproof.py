import csv,json,subprocess,sys,tempfile,unittest
from decimal import Decimal as D
from pathlib import Path
from carbonproof import reconcile

M="co2_mm_mlo.csv"; A="co2_gr_mlo.csv"

def data(p):
    return [x.strip() for x in Path(p).read_text().splitlines() if x.strip() and not x.startswith("#")]

class Tests(unittest.TestCase):
    def test_full_independent_decimal_ledger(self):
        result=reconcile(M,A,1959,2025)
        self.assertEqual(result["status_counts"]["match"],67)
        monthly={(int(x["year"]),int(x["month"])):D(x["deseasonalized"]) for x in csv.DictReader(data(M))}
        for r in result["years"]:
            y=r["year"]; t=0
            for m in (11,12,1,2):
                old=y-1 if m>=11 else y
                t+=monthly[old+1,m]-monthly[old,m]
            self.assertEqual(D(r["reconstructed_ppm_per_year"]),t/4)
    def test_published_control_2025(self):
        r=reconcile(M,A,2025,2025)["years"][0]
        self.assertEqual([r[k] for k in ("reconstructed_ppm_per_year","published_ppm_per_year","difference_ppm_per_year")],["2.2275","2.2300","-0.0025"])
    def test_relocation_and_historical_labels(self):
        a=reconcile(M,A,2022,2022)["years"][0]
        self.assertEqual([x["month"] for x in a["window_months"] if x["relocation_period"]],["2022-12","2023-01","2023-02"])
        b=reconcile(M,A,1959,1959)["years"][0]
        self.assertTrue(all(x["coverage"]=="historical-coverage-unspecified" for x in b["window_months"]))
        self.assertEqual(reconcile(M,A,1959,1959,observed_only=True)["years"][0]["status"],"incomplete-month-window")
    def test_incomplete_period(self):
        a=reconcile(M,A,2026,2026)["years"][0]
        self.assertEqual(a["status"],"incomplete-month-window")
        self.assertIsNone(a["reconstructed_ppm_per_year"])
    def test_tampered_annual_strict_exit(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d,"annual.csv");p.write_text("year,ann inc,unc\n2025,2.73,0.11\n")
            t=subprocess.run([sys.executable,"carbonproof.py",M,str(p),"2025","2025","--require-match"],capture_output=True)
            self.assertEqual(t.returncode,1)
            self.assertEqual(json.loads(t.stdout)["years"][0]["status"],"difference")
    def test_duplicate_month_fails(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d,"monthly.csv"); a=data(M);p.write_text("\n".join(a+[a[-1]])+"\n")
            with self.assertRaisesRegex(ValueError,"duplicate month"): reconcile(p,A,2025,2025)
    def test_unpublished_complete_window_distinguished(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d,"annual.csv");p.write_text("year,ann inc,unc\n")
            self.assertEqual(reconcile(M,p,2025,2025)["years"][0]["status"],"unpublished-year")
    def test_cli_exact_archive(self):
        self.assertEqual(subprocess.check_output([sys.executable,"carbonproof.py",M,A,"1959","2025","--require-match"]),Path("EXAMPLE-RESULT.json").read_bytes())
if __name__=="__main__": unittest.main()
