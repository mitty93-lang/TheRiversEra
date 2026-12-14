import csv,json,subprocess,sys,tempfile,unittest
from decimal import Decimal as D
from pathlib import Path
from subgroupguard import chart

P="wafer-groups.csv"

class Tests(unittest.TestCase):
    def test_primary_source_unmodified_values(self):
        raw=Path("CCXBAR.DAT").read_text().split("--------------------",1)[1].splitlines()
        a=[v.split() for v in raw if v.strip()]
        with open(P,newline="") as f:b=list(csv.DictReader(f))
        self.assertEqual(len(a),100)
        self.assertEqual(a,[[r["value"],str(int(r["group"].split("-")[1]))] for r in b])
    def test_conform_to_NIST_independent_Decimal(self):
        with open(P,newline="") as f:r=list(csv.DictReader(f))
        by_day={}
        for row in r:by_day.setdefault(row["group"],[]).append(D(row["value"]))
        base=[by_day[f"day-{i:02d}"] for i in range(1,13)]
        center=sum(sum(q) for q in base)/60
        spread=sum(max(q)-min(q) for q in base)/12
        low=center-D(".577")*spread;high=center+D(".577")*spread;range_hi=D("2.115")*spread
        want=[k for k,q in by_day.items() if not low<=sum(q)/5<=high or max(q)-min(q)>range_hi]
        actual=chart(P)
        self.assertEqual([x["group"] for x in actual["groups"] if x["signals"]],want)
        self.assertEqual(want,["day-18","day-19","day-20"])
        self.assertEqual(actual["limits"]["mean"]["upper"],"24.417875")
    def test_holdout_doesnt_change_baseline(self):
        src=Path(P).read_text();changed=src.replace("review,day-20,27.8","review,day-20,1000")
        self.assertEqual(chart(self.fixture(changed))["limits"],chart(P)["limits"])
    def test_ragged_groups_rejected(self):
        src=Path(P).read_text().splitlines()
        with self.assertRaisesRegex(ValueError,"equal"):chart(self.fixture("\n".join(src[:-1])+"\n"))
    def test_zero_variation_refused(self):
        p=self.fixture("phase,group,value\n"+"".join(f"baseline,b{i},1\nbaseline,b{i},1\n" for i in range(5))+"review,r,1\nreview,r,1\n")
        with self.assertRaisesRegex(ValueError,"zero"):chart(p)
    def test_group_reuse_rejected(self):
        src=Path(P).read_text()+"review,day-03,24\n"
        with self.assertRaisesRegex(ValueError,"repeat"):chart(self.fixture(src))
    def test_phase_leakage_rejected(self):
        src=Path(P).read_text().replace("review,day-20,","baseline,day-20,")
        with self.assertRaisesRegex(ValueError,"precede"):chart(self.fixture(src))
    def test_cli_exact_and_review_exit(self):
        a=[sys.executable,"subgroupguard.py",P]
        self.assertEqual(subprocess.check_output(a),Path("EXAMPLE-RESULT.json").read_bytes())
        self.assertEqual(subprocess.run(a+["--require-zero-signals"],capture_output=True).returncode,1)
    def fixture(self,raw):
        t=tempfile.TemporaryDirectory();self.addCleanup(t.cleanup)
        p=Path(t.name,"case.csv");p.write_text(raw);return p
if __name__=="__main__":unittest.main()
