import copy,json,random,subprocess,sys,tempfile,unittest
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from gradelens import report,rounded
ROOT=Path(__file__).resolve().parent
def solve(obj):
    return report(json.loads(json.dumps(obj),parse_float=Decimal))
def current(ans):
    return ans["current"]["overall_percent"]

class GradeTests(unittest.TestCase):
    def setUp(self):
        self.example=json.loads((ROOT/"example.json").read_text())
    def cli(self,*args):
        return subprocess.run([sys.executable,"-B",str(ROOT/"gradelens.py"),*map(str,args)],
                              capture_output=True,text=True)

    def test_vendor_worked_arithmetic(self):
        d=solve(self.example)
        self.assertEqual(current(d),{"decimal":"91.4286","exact":"640/7"})
        self.assertEqual(d["all_ungraded_as_zero"]["overall_percent"]["decimal"],"64.0000")
        first=d["target"]["scenarios"]["other_ungraded_ignored"]
        self.assertEqual(first["minimum_score"]["exact"],"87")
        self.assertEqual(first["score_rounded_up"],"87")
        self.assertEqual(first["grade_at_full_score"]["decimal"],"94.0000")
        self.example["groups"][-1]["assignments"][0].update(status="graded",points=87)
        del self.example["target"]
        self.assertEqual(current(solve(self.example))["exact"],"901/10")

    def test_points_weight_within_group_and_statuses(self):
        g={"groups":[{"id":"A","weight":100,"assignments":[
           {"id":"I","status":"graded","max_points":100,"points":95},
           {"id":"J","status":"graded","max_points":10,"points":5},
           {"id":"K","status":"missing","max_points":10},
           {"id":"L","status":"excused","max_points":800},
           {"id":"M","status":"ungraded","max_points":5}]}]}
        d=solve(g)
        self.assertEqual(current(d)["exact"],"250/3")
        self.assertEqual(d["all_ungraded_as_zero"]["overall_percent"]["exact"],"80")
        self.assertEqual(d["status_counts"],{"graded":2,"missing":1,"excused":1,"ungraded":1})

    def test_independent_bruteforce_target_crosscheck(self):
        rand=random.Random(81725)
        for n in range(150):
            earned=rand.randrange(21);wanted=rand.randrange(101)
            g={"groups":[{"id":"A","weight":40,"assignments":[
               {"id":"Known","status":"graded","max_points":20,"points":earned}]},
               {"id":"B","weight":60,"assignments":[{"id":"ToDo","status":"ungraded","max_points":10},
               {"id":"Later","status":"ungraded","max_points":3}]}],
               "target":{"assignment":"ToDo","percentage":wanted,"score_places":2}}
            scenarios=solve(g)["target"]["scenarios"]
            for label,denom in (("other_ungraded_ignored",10),("other_ungraded_as_zero",13)):
                optimum=next((step for step in range(1001) if 2*earned+Fraction(60*step,100*denom)>=wanted),None)
                actual=scenarios[label].get("score_rounded_up")
                self.assertEqual(Fraction(actual)*100 if actual else None,optimum,(n,label))

    def test_no_active_weight_or_zero_weight_target(self):
        g={"groups":[{"id":"A","weight":100,"assignments":[]},{"id":"B","weight":0,"assignments":[
           {"id":"T","status":"ungraded","max_points":10}]}],
           "target":{"assignment":"T","percentage":50}}
        d=solve(g)
        self.assertIsNone(current(d))
        self.assertEqual(d["target"]["scenarios"]["other_ungraded_ignored"]["status"],"no_positive_active_weight")

    def test_rounding_up_does_not_overpromise(self):
        ex={"groups":[{"id":"A","weight":100,"assignments":[{"id":"T","status":"ungraded","max_points":1.3}]}],
            "target":{"assignment":"T","percentage":100,"score_places":0}}
        d=solve(ex)["target"]["scenarios"]["other_ungraded_ignored"]
        self.assertEqual(d["status"],"exact_target_with_finer_score")
        self.assertEqual(d["minimum_score"]["exact"],"13/10")
        self.assertIsNone(d["score_rounded_up"])
        self.assertEqual(rounded(Fraction(1,3),2,True),"0.34")

    def test_out_of_range_and_precision_rejected(self):
        for v in (-1,21,"20",0.0000001,True):
            ex=copy.deepcopy(self.example);ex["groups"][0]["assignments"][0]["points"]=v
            with self.assertRaises(ValueError): solve(ex)

    def test_duplicate_and_weight_validation(self):
        for field,value in (("id","GroupA"),("weight",49)):
            ex=copy.deepcopy(self.example);ex["groups"][1][field]=value
            with self.assertRaises(ValueError):solve(ex)
        ex=copy.deepcopy(self.example);ex["groups"][1]["assignments"][0]["id"]="A1"
        with self.assertRaisesRegex(ValueError,"duplicate assignment"):solve(ex)

    def test_missing_status_cannot_sneak_points(self):
        ex=copy.deepcopy(self.example);ex["groups"][0]["assignments"][0]["status"]="missing"
        with self.assertRaisesRegex(ValueError,"only graded"):solve(ex)

    def test_target_must_name_ungraded_assignment(self):
        ex=copy.deepcopy(self.example);ex["target"]["assignment"]="C2"
        with self.assertRaisesRegex(ValueError,"ungraded"):solve(ex)

    def test_cli_output_and_file_preservation(self):
        src=ROOT/"example.json";before=src.read_bytes()
        d=self.cli(src)
        self.assertEqual(d.returncode,0,d.stderr)
        self.assertEqual(json.loads(d.stdout)["schema"],"gradelens.report.v1")
        self.assertIn("Current grade: 91.4286%",self.cli(src,"--summary").stdout)
        self.assertEqual(src.read_bytes(),before)

    def test_duplicate_json_fields_size_and_encoding(self):
        with tempfile.TemporaryDirectory() as tmp:
            f=Path(tmp,"test.json")
            f.write_text('{"groups":[],"groups":[]}')
            self.assertIn("duplicate JSON",self.cli(f).stderr)
            f.write_bytes(b" "*(524289))
            self.assertIn("512 KiB",self.cli(f).stderr)
            f.write_bytes(b"\xff")
            self.assertEqual(self.cli(f).returncode,2)


    def test_maximum_gradebook_and_fractional_weights(self):
        groups=[]
        for i in range(40):
            groups.append({"id":"Group"+str(i),"weight":2.5,"assignments":[
                {"id":f"Item{i}_{j}","max_points":2.5,"points":1.25,"status":"graded"} for j in range(50)]})
        self.assertEqual(current(solve({"groups":groups}))["exact"],"50")
        groups[0]["assignments"].append({"id":"TooMany","status":"ungraded","max_points":1})
        with self.assertRaisesRegex(ValueError,"2,000"):solve({"groups":groups})
