import json,subprocess,sys,unittest
from fractions import Fraction
from pathlib import Path
from gridsurvey import survey
def fixture():return json.loads(Path("example.json").read_bytes())
def go(x):return survey(json.dumps(x).encode())
class Checks(unittest.TestCase):
    def test_results(self):
        a=go(fixture())
        self.assertEqual((a["area_unit"],a["review_count"]),("cm^2",1))
        self.assertEqual([o["computed_area"] for o in a["outlines"]],["4","3/4"])
        self.assertTrue(a["outlines"][0]["grid_audit"]["grid_area_equal"])
        self.assertEqual(a["outlines"][0]["grid_audit"]["method"],"independent_half_plane_enumeration")
    def test_off_grid(self):
        d=fixture();d["outlines"][0]["vertices"][0][0]="0.25"
        self.assertIn("integer_grid_not_applicable",go(d)["outlines"][0]["issues"])
    def test_independent_geometry_oracle(self):
        for w in range(1,8):
            for h in range(1,8):
                x=fixture();x["outlines"]=[dict(id="polygon",integer_grid_audit=True,recorded_area="0",vertices=[["0","0"],[str(w),"0"],[str(w),str(h)],["0",str(h)]])]
                r=go(x)["outlines"][0];self.assertEqual(Fraction(r["computed_area"]),Fraction(w*h,4))
                self.assertEqual(r["grid_audit"]["interior_points"],(w-1)*(h-1))
                self.assertEqual(r["grid_audit"]["boundary_points"],2*(w+h))
    def test_no_self_intersection(self):
        d=fixture();d["outlines"][0]["vertices"][1:3]=reversed(d["outlines"][0]["vertices"][1:3])
        with self.assertRaises(ValueError):go(d)
    def test_inclusive_tolerance(self):
        d=fixture();d["outlines"][0]["recorded_area"]="4.05"
        self.assertFalse(go(d)["outlines"][0]["issues"])
    def test_csv(self):
        p=subprocess.run([sys.executable,"gridsurvey.py","example.json","--csv"],capture_output=True,text=True)
        self.assertEqual(p.returncode,1);self.assertIn("triangle-sample,cm^2,3/4",p.stdout)
