import json,math,subprocess,sys,unittest
from pathlib import Path
from reverbbudget import plan
ROOT=Path(__file__).parent
def sample(name="example-treatment"):
    return json.loads((ROOT/(name+".json")).read_text())
class Tests(unittest.TestCase):
    def test_montana_published_sabine(self):
        r=plan(sample("example-reference"))
        self.assertEqual(r["volume_m3"],1200)
        self.assertEqual(r['bands']['500']['equivalent_absorption_m2'],348)
        self.assertEqual(round(r['bands']['500']['sabine_seconds'],2),.56)
    def test_reference_eyring_independent_formula(self):
        b=plan(sample("example-reference"))['bands']['500']
        self.assertAlmostEqual(b['eyring_seconds'],.161*1200/(880*math.log(880/532)))
    def test_all_band_binding(self):
        q=plan(sample())['treatment']
        self.assertAlmostEqual(q['evaluated_area_m2'],q['required_area_by_target_band_m2']['1000'])
        self.assertTrue(q['feasible'])
        self.assertLessEqual(q['bands']['500']['sabine_seconds'],.65)
        self.assertAlmostEqual(q['bands']['1000']['sabine_seconds'],.55)
    def test_eyring_target_inverse(self):
        x=sample();x['treatment'].update(model='eyring',target_seconds={'500':.65})
        r=plan(x)['treatment']
        self.assertTrue(r['feasible'])
        self.assertAlmostEqual(r['bands']['500']['eyring_seconds'],.65)
    def test_insufficient_area_and_zero_gain(self):
        x=sample();x['treatment']['available_area_m2']=1
        r=plan(x)['treatment'];self.assertFalse(r['feasible'])
        self.assertEqual(r['blocking_bands']['500'],'insufficient_available_area')
        self.assertEqual(r['evaluated_area_m2'],1)
        x['treatment']['new_absorption']['500']=x['surfaces']['ceiling']['500']
        r=plan(x)['treatment'];self.assertIsNone(r['required_area_by_target_band_m2']['500'])
        self.assertEqual(r['blocking_bands']['500'],'replacement_adds_no_absorption')
    def test_zero_absorption_and_perfect_limit(self):
        x=sample("example-reference")
        for m in x['surfaces'].values():m['500']=0
        a=plan(x)['bands']['500']
        self.assertIsNone(a['sabine_seconds']); self.assertIsNone(a['eyring_seconds'])
        for m in x['surfaces'].values():m['500']=1
        self.assertEqual(plan(x)['bands']['500']['eyring_seconds'],0)
    def test_already_meets_target(self):
        x=sample();x['treatment']['target_seconds']={'500':2}
        self.assertEqual(plan(x)['treatment']['evaluated_area_m2'],0)
    def test_input_validation(self):
        for bad in ([500,250],[500,500],[100000],[True]):
            x=sample();x['bands_hz']=bad
            with self.assertRaises(ValueError):plan(x)
        x=sample();x['treatment']['available_area_m2']=41
        with self.assertRaises(ValueError):plan(x)
        x=sample();x['treatment']['new_absorption']['1000']=.1
        with self.assertRaises(ValueError):plan(x)
    def test_cli_fixture(self):
        p=subprocess.run([sys.executable,"reverbbudget.py","example-treatment.json"],cwd=ROOT,text=True,capture_output=True,check=True,timeout=5)
        self.assertEqual(p.stdout,(ROOT/"EXAMPLE-RESULT.json").read_text())
    def test_cli_bad_input(self):
        p=subprocess.run([sys.executable,"reverbbudget.py","missing.json"],cwd=ROOT,text=True,capture_output=True,timeout=5)
        self.assertEqual((p.returncode,p.stdout),(2,""))
