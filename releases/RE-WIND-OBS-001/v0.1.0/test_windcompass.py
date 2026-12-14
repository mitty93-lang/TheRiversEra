import cmath,math,hashlib,json,subprocess,sys,tempfile,unittest
from pathlib import Path
from windcompass import audit,summarize
D="duck-20240320-wind.json"; M="duck-manifest.json"

class Tests(unittest.TestCase):
    def test_true_north_wrap(self):
        r=summarize([8,8],[(8,359),(8,1)],0)
        self.assertEqual(r["resultant_from_true_deg"],0)
        self.assertEqual(r["unit_vector_from_true_deg"],0)
    def test_opposing_directions_not_reported_as_north(self):
        r=summarize([10,10],[(10,90),(10,270)],0)
        self.assertIsNone(r["resultant_from_true_deg"])
        self.assertIsNone(r["unit_vector_from_true_deg"])
        self.assertEqual(r["resultant_speed_m_s"],0)
    def test_wind_weighting_and_calm(self):
        r=summarize([8,2,0],[(8,90),(2,0)],1)
        self.assertAlmostEqual(r["resultant_speed_m_s"],math.sqrt(68)/3,places=6)
        self.assertAlmostEqual(r["resultant_from_true_deg"],math.degrees(math.atan2(8,2)),places=6)
        self.assertEqual(r["unit_vector_from_true_deg"],45)
    def test_authentic_independent_complex_arithmetic(self):
        d=json.loads(Path(D).read_bytes())["data"]
        got=audit(D,M,360)["blocks"]
        self.assertEqual(len(d),240)
        for i,q in enumerate(got):
            z=d[i*60:i*60+60]
            c=[cmath.rect(float(x["s"]),math.radians(float(x["d"]))) for x in z]
            u=[cmath.rect(1.,math.radians(float(x["d"]))) for x in z]
            self.assertTrue(q["complete"]);self.assertEqual(q["direction_samples"],60)
            s=q["summary"]
            self.assertAlmostEqual(s["resultant_speed_m_s"],abs(sum(c))/60,places=6)
            self.assertAlmostEqual(s["resultant_from_true_deg"],math.degrees(cmath.phase(sum(c)))%360,places=6)
            self.assertAlmostEqual(s["unit_vector_from_true_deg"],math.degrees(cmath.phase(sum(u)))%360,places=6)
    def test_bad_or_missing_input_distinct(self):
        x=json.loads(Path(D).read_text());x["data"][0]["f"]="1,0";x["data"][1]["d"]="";x["data"].pop(2)
        a,b=self.fixture(x)
        r=audit(a,b,360)["blocks"][0]
        self.assertEqual([y[1] for y in r["exceptions"]],["flagged-observation","missing-direction","missing-record"])
        self.assertEqual(r["scalar_samples"],58)
        self.assertEqual(r["direction_samples"],57)
        self.assertFalse(r["complete"])
    def test_duplicate_time_rejected(self):
        x=json.loads(Path(D).read_text());x["data"][1]["t"]=x["data"][0]["t"]
        a,b=self.fixture(x)
        with self.assertRaisesRegex(ValueError,"duplicate"):audit(a,b,360)
    def test_station_or_digest_rejected(self):
        x=json.loads(Path(D).read_text());x["metadata"]["id"]="1234567"
        a,b=self.fixture(x)
        with self.assertRaisesRegex(ValueError,"identity"):audit(a,b,360)
        with self.assertRaisesRegex(ValueError,"exact"):audit(D,b,360)
    def test_cli_exact_readback(self):
        self.assertEqual(subprocess.check_output([sys.executable,"windcompass.py",D,M,"--require-complete"]),Path("EXAMPLE-RESULT.json").read_bytes())
    def fixture(self,x):
        d=tempfile.TemporaryDirectory();self.addCleanup(d.cleanup)
        p,q=Path(d.name,D),Path(d.name,M)
        p.write_text(json.dumps(x));m=json.loads(Path(M).read_text())
        m["sha256"]=hashlib.sha256(p.read_bytes()).hexdigest();q.write_text(json.dumps(m))
        return p,q
if __name__=="__main__":unittest.main()
