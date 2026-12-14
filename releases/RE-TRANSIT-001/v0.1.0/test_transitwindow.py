import json,subprocess,sys,tempfile,unittest
from fractions import Fraction as F
from pathlib import Path
from transitwindow import candidates,number,run

S="nasa-ps-hot-jupiters.csv"
B="observing-blocks.csv"

class Tests(unittest.TestCase):
    def test_archive_and_real_control(self):
        r=run(S,B,F(1))
        self.assertEqual(r["eligible_planets"],["HAT-P-1 b"])
        self.assertEqual(len(r["excluded"]),3)
        b={x["block_id"]:x["results"] for x in r["blocks"]}
        self.assertEqual(b["full-candidate"][0]["status"],"full-envelope")
        self.assertEqual(b["full-candidate"][0]["midpoint_bjd_tdb"],"2461387.864321840")
        self.assertEqual(b["clipped-candidate"][0]["status"],"partial-envelope")
        self.assertEqual(b["empty-control"],[])
    def test_corner_enclosure_300_cases(self):
        p,pu,pd,e,eu,ed,d,du=map(F,("4",".02","-.01","2459000",".007","-.003","2",".2"))
        for j in range(-150,150):
            t=e+j*p
            got=list(candidates((p,pu,pd,e,eu,ed,d,du),t-p/4,t+p/4,F(1)))
            actual=next(g for g in got if g["cycle"]==j)
            corners=[ee+j*pp+sign*(d+du)/48 for ee in (e+ed,e+eu) for pp in (p+pd,p+pu) for sign in (-1,1)]
            for key,ref in [("earliest_contact_bjd_tdb",min(corners)),("latest_contact_bjd_tdb",max(corners))]:
                self.assertLessEqual(abs(F(actual[key])-ref),F(1,2_000_000_000))
    def test_edge_envelope_hit_despite_midpoint_outside(self):
        q=tuple(map(F,("4",".02","-.01","2459000",".007","-.003","2",".2")))
        a=F("2458999.94");b=F("2458999.96")
        r=list(candidates(q,a,b,F(1)))
        self.assertEqual(r[0]["status"],"partial-envelope")
        self.assertGreater(F(r[0]["midpoint_bjd_tdb"]),b)
    def test_no_extrapolation_between_disjoint_windows(self):
        q=tuple(map(F,("4",".02","-.01","2459000",".007","-.003","2",".2")))
        self.assertEqual(list(candidates(q,F("2459002"),F("2459002.01"),F(1))),[])
    def test_reject_invalid_block(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t,"bad.csv")
            p.write_text("block_id,start_bjd_tdb,end_bjd_tdb\nwrong,100,101\n")
            with self.assertRaises(ValueError): run(S,p,F(1))
    def test_uncertainty_is_not_discarded(self):
        a=run(S,B,F(0));b=run(S,B,F(1))
        def w(r): return F(next(x for x in r["blocks"] if x["block_id"]=="full-candidate")["results"][0]["envelope_width_minutes"])
        self.assertGreater(w(b),w(a))
    def test_exact_cli(self):
        got=subprocess.check_output([sys.executable,"transitwindow.py",S,B])
        self.assertEqual(got,Path("EXAMPLE-RESULT.json").read_bytes())
    def test_variation_row_excluded(self):
        import csv
        with tempfile.TemporaryDirectory() as t:
            p=Path(t,"edited.csv")
            with open(S,newline="") as f:
                r=csv.DictReader(f); row=next(r)
                with p.open("w",newline="") as q:
                    w=csv.DictWriter(q,r.fieldnames);w.writeheader();row["ttv_flag"]="1";w.writerow(row)
            out=run(p,B,F(1))
            self.assertEqual(out["eligible_planets"],[])
            self.assertEqual(out["excluded"][0]["reason"],"timing-variation-or-unknown")

if __name__=="__main__": unittest.main()
