import copy,itertools,json,os,random,subprocess,sys,tempfile,unittest
from pathlib import Path
from recallgarden import minimum_matching,plan

ROOT=Path(__file__).resolve().parent

class RecallTests(unittest.TestCase):
    def setUp(self):
        self.example=json.loads((ROOT/"example.json").read_text())

    def cli(self,*args):
        return subprocess.run([sys.executable,str(ROOT/"recallgarden.py"),*map(str,args)],
                              capture_output=True,text=True,env={**os.environ,"PYTHONDONTWRITEBYTECODE":"1"})

    def test_example_cli(self):
        cli=self.cli(ROOT/"example.json","--strict")
        self.assertEqual(cli.returncode,0,cli.stderr)
        d=json.loads(cli.stdout)
        self.assertEqual(d["scheduled_count"],4)
        self.assertEqual(d["total_shift_days"],1)
        self.assertEqual({(r["topic"],r["review"],r["scheduled"]) for r in d["scheduled"]},
            {("Geometry",1,"2026-12-13"),("Vocabulary",1,"2026-12-14"),
             ("Vocabulary",2,"2026-12-18"),("Geometry",2,"2026-12-21")})

    def test_reassignment_spares_constrained_review(self):
        self.assertEqual(minimum_matching([[(0,0),(1,1)],[(0,0)]],[1,1]),[1,0])

    def test_minimum_shift_at_full_coverage(self):
        self.assertEqual(minimum_matching([[(0,0),(1,4)],[(0,0),(1,2)]],[1,1]),[0,1])

    def test_exhaustive_reference_crosscheck(self):
        randomizer=random.Random(52348)
        for trial in range(150):
            caps=[randomizer.choice([0,1,2]) for _ in range(3)]
            opts=[[(j,randomizer.randrange(4)) for j in range(3) if randomizer.random()>.3] for _ in range(4)]
            costs=[dict(o) for o in opts]
            def objective(a):
                if any(a.count(j)>caps[j] for j in range(3)):
                    return (1,0)
                return (-sum(j is not None for j in a),sum(costs[i][j] for i,j in enumerate(a) if j is not None))
            choices=[(None,*c) for c in costs]
            reference=min(map(objective,itertools.product(*choices)))
            actual=minimum_matching(opts,caps)
            self.assertEqual(objective(actual),reference,trial)

    def test_capacity_ledger(self):
        d=plan(self.example)
        for day in d["daily_capacity"]:
            self.assertEqual(day["available_minutes"]-day["assigned_minutes"],day["remaining_minutes"])
            self.assertGreaterEqual(day["remaining_minutes"],0)

    def test_conflicts_and_partial_exit(self):
        self.example["available"][1]["minutes"]=19
        d=plan(self.example)
        self.assertFalse(d["complete"])
        self.assertEqual(d["scheduled_count"],3)
        self.assertEqual(d["unscheduled"][0]["reason"],"capacity_conflict")
        with tempfile.TemporaryDirectory() as t:
            f=Path(t,"request.json");f.write_text(json.dumps(self.example))
            self.assertEqual(self.cli(f).returncode,0)
            self.assertEqual(self.cli(f,"--strict").returncode,1)

    def test_no_slots_missed_and_too_short(self):
        self.example["as_of"]="2026-12-15"
        self.example["available"]=self.example["available"][2:]
        self.example["available"][0]["minutes"]=10
        d=plan(self.example)
        self.assertEqual({r["reason"] for r in d["unscheduled"]},{"window_before_plan_start","no_full_slot_in_window"})

    def test_overlapping_same_topic_rejected(self):
        self.example["topics"][0]["reviews"][1]={"after_days":2,"flex_days":0}
        with self.assertRaisesRegex(ValueError,"nonoverlapping"):
            plan(self.example)

    def test_bounded_input_and_duplicate_keys(self):
        with tempfile.TemporaryDirectory() as d:
            f=Path(d,"input.json")
            f.write_text('{"as_of":"2026-12-13","as_of":"2026-12-14"}')
            self.assertIn("duplicate JSON field",self.cli(f).stderr)
            f.write_bytes(b" "*524289)
            self.assertIn("512 KiB",self.cli(f).stderr)

    def test_leap_day_and_determinism(self):
        data={"as_of":"2028-02-29","minutes_per_review":20,
            "available":[{"date":"2028-02-29","minutes":20}],
            "topics":[{"id":"Review","learned_on":"2028-02-28","due":"2028-03-01",
            "reviews":[{"after_days":1,"flex_days":0}]}]}
        self.assertEqual(plan(data)["scheduled"][0]["scheduled"],"2028-02-29")
        alternative=copy.deepcopy(self.example)
        alternative["topics"].reverse();alternative["available"].reverse()
        self.assertEqual(plan(self.example),plan(alternative))

    def test_date_and_numeric_validation(self):
        for setting,change in (("as_of","2026-2-01"),("minutes_per_review",True),("minutes_per_review",0)):
            candidate=dict(self.example,**{setting:change})
            with self.assertRaises(ValueError):plan(candidate)


    def test_request_limit_and_full_calendar(self):
        from datetime import date,timedelta
        start=date(2028,1,1)
        data={"as_of":str(start),"minutes_per_review":20,
              "available":[{"date":str(start+timedelta(days=i)),"minutes":20} for i in range(366)],
              "topics":[{"id":"Topic"+str(i),"learned_on":str(start),"due":str(start+timedelta(days=365)),
                         "reviews":[{"after_days":i+1,"flex_days":30}]} for i in range(200)]}
        d=plan(data)
        self.assertEqual(d["scheduled_count"],200)
        self.assertEqual(d["total_shift_days"],0)
        self.assertEqual(len(d["daily_capacity"]),366)
