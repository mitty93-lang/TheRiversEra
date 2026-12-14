import hashlib,json,subprocess,sys,tempfile,unittest
from decimal import Decimal as D
from pathlib import Path
from fractions import Fraction as F
from tidetrace import audit
O="sf-observed.json";P="sf-predicted.json";M="sf-manifest.json"

class Tests(unittest.TestCase):
    def test_independent_actual_NOAA_join(self):
        a={x["t"]:D(x["v"]) for x in json.loads(Path(O).read_bytes())["data"]}
        b={x["t"]:D(x["v"]) for x in json.loads(Path(P).read_bytes())["predictions"]}
        self.assertEqual(a.keys(),b.keys())
        rr={k:v-b[k] for k,v in a.items()}
        r=audit(O,P,M,F(".4"),True)
        self.assertEqual((r["accepted_pairs"],r["preliminary_pairs"],r["verified_pairs"]),(480,480,0))
        self.assertEqual(D(r["mean_residual_m"]),sum(rr.values())/len(rr))
        self.assertEqual(D(r["max_residual_m"]),max(rr.values()))
        self.assertEqual(r["max_utc"],"2024-02-05T02:12Z")
    def test_preliminary_excluded_by_default(self):
        out=audit(O,P,M,F(".4"),False)
        self.assertEqual(out["accepted_pairs"],0)
        self.assertEqual(out["exceptions"][0]["reasons"],["preliminary-not-enabled"])
        self.assertIsNone(out["max_residual_m"])
    def test_gap_breaks_run(self):
        t=json.loads(Path(P).read_bytes());gone=t["predictions"].pop(91)["t"]
        o,p,m=self.temp(pred=t)
        out=audit(o,p,m,F(0),True)
        self.assertEqual(out["accepted_pairs"],479)
        self.assertTrue(any(x["utc"]==gone.replace(" ","T")+"Z" and x["reasons"]==["missing-prediction"] for x in out["exceptions"]))
        self.assertTrue(all(not x["start_utc"]<gone.replace(" ","T")+"Z"<x["end_utc"] for x in out["above_threshold_runs"]))
    def test_inferred_verified_and_prelim_counter_distinction(self):
        a=json.loads(Path(O).read_bytes())
        a["data"][0].update(q="v",f="1,0,0,0")
        a["data"][1].update(q="v",f="0,0,0,0")
        a["data"][2].update(q="p",f="3,0,0,0")
        o,p,m=self.temp(obs=a)
        r=audit(o,p,m,F(".4"),True)
        self.assertEqual((r["accepted_pairs"],r["verified_pairs"]),(479,1))
        self.assertEqual(r["exceptions"][0]["reasons"],["inferred-observation"])
    def test_duplicate_refused(self):
        t=json.loads(Path(P).read_bytes());t["predictions"].append(t["predictions"][0])
        o,p,m=self.temp(pred=t)
        with self.assertRaisesRegex(ValueError,"duplicate"):audit(o,p,m,F(".4"),True)
    def test_digest_and_station_gate(self):
        a=json.loads(Path(O).read_bytes());a["metadata"]["id"]="9414291"
        o,p,m=self.temp(obs=a)
        with self.assertRaisesRegex(ValueError,"station or"):audit(o,p,m,F(".4"),True)
        with self.assertRaisesRegex(ValueError,"SHA"):audit(O,P,m,F(".4"),True)
    def test_cli_strict_gate_and_exact_report(self):
        args=[sys.executable,"tidetrace.py",O,P,M,"--require-complete"]
        r=subprocess.run(args,capture_output=True)
        self.assertEqual(r.returncode,1)
        self.assertEqual(subprocess.check_output(args+["--allow-preliminary"]),Path("EXAMPLE-RESULT.json").read_bytes())
    def test_threshold_gte(self):
        r=audit(O,P,M,F(".8"),True)
        self.assertTrue(r["above_threshold_runs"])
        self.assertEqual(sum(x["observations"] for x in r["above_threshold_runs"]),1)
    def temp(self,obs=None,pred=None):
        t=tempfile.TemporaryDirectory();self.addCleanup(t.cleanup)
        a,b,m=[Path(t.name,x) for x in (O,P,M)]
        a.write_bytes(Path(O).read_bytes() if obs is None else json.dumps(obs).encode())
        b.write_bytes(Path(P).read_bytes() if pred is None else json.dumps(pred).encode())
        v=json.loads(Path(M).read_bytes())
        v.update(observation_sha256=hashlib.sha256(a.read_bytes()).hexdigest(),prediction_sha256=hashlib.sha256(b.read_bytes()).hexdigest())
        m.write_text(json.dumps(v));return a,b,m

if __name__=="__main__":unittest.main()
