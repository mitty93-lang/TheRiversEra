# SPDX-License-Identifier: MIT
import csv,io,json,math,subprocess,sys,unittest
from seatledger import allocate,parse,ticket

def history():
    with open("census2020.csv",encoding="utf8",newline="") as f:
        return parse(csv.DictReader(f))

def loads(raw):
    return parse(csv.DictReader(io.StringIO(raw)))

class SeatTests(unittest.TestCase):
    def test_all_50_census_rows_and_total(self):
        p,e=history(); r=allocate(p,435,e)
        self.assertEqual((r["units"],r["population_sum"],r["seats"]),(50,331108434,435))
        self.assertEqual(r["benchmark"],{"matched_units":50,"mismatches":[]})
    def test_primary_cutoff(self):
        p,e=history(); r=allocate(p,435,e)
        self.assertEqual((r["last_priority_award"]["unit"],r["last_priority_award"]["unit_seat"]),("Minnesota",8))
        self.assertAlmostEqual(float(r["last_priority_award"]["priority_display"]),762997.705266,places=5)
        self.assertEqual((r["next_unawarded_priority"]["unit"],r["next_unawarded_priority"]["unit_seat"]),("New York",27))
        self.assertFalse(r["cutoff_tie"])
    def test_independent_full_sorted_priority_list(self):
        p,_=history(); r=allocate(p,435,trace=True)
        # Separate formulation uses floating geometric means and sorts a full table.
        q=[(-value/math.sqrt(n*(n-1)),label,n) for label,value in p.items() for n in range(2,387)]
        want=[(label,n) for _,label,n in sorted(q)[:385]]
        got=[(k["unit"],k["unit_seat"]) for k in r["priority_trace"]]
        self.assertEqual(got,want)
    def test_exact_tie_not_erased_by_display(self):
        r=allocate({"B":5,"A":5,"C":1},4,trace=True)
        self.assertTrue(r["cutoff_tie"])
        self.assertEqual(r["exact_ties_among_awarded_choices"],1)
        self.assertEqual(r["priority_trace"][0]["unit"],"A")
    def test_high_integer_priority(self):
        a=ticket(99999999999998,"A",2)
        b=ticket(99999999999999,"B",2)
        self.assertLess(b,a)
        r=allocate({"A":99999999999998,"B":99999999999999},3)
        self.assertEqual(r["last_priority_award"]["unit"],"B")
    def test_equal_populations_balance(self):
        r=allocate({"A":100,"B":100,"C":100},10)
        self.assertEqual([x["seats"] for x in r["allocation"]],[4,3,3])
    def test_base_only(self):
        r=allocate({"One":10,"Two":20},2)
        self.assertIsNone(r["last_priority_award"])
        self.assertEqual(r["next_unawarded_priority"]["unit"],"Two")
    def test_bad_population_and_schema(self):
        for s in ("","unit,population\nx,0\n","unit,population\nx,1e3\n","unit,population\nx,2\nx,3\n",
                  "unit,population,expected_seats\nx,3,0\n","unit,population\nx,2,3\n"):
            with self.assertRaises(ValueError): loads(s)
    def test_bad_house(self):
        for n in (0,1,10001):
            with self.assertRaises(ValueError): allocate({"A":1,"B":1},n)
    def test_cli_reference_and_mismatch(self):
        args=[sys.executable,"-B","seatledger.py","census2020.csv","--seats"]
        ok=json.loads(subprocess.check_output(args+["435"]))
        self.assertEqual(ok["benchmark"]["matched_units"],50)
        bad=subprocess.run(args+["436"],capture_output=True)
        self.assertEqual(bad.returncode,3)
        self.assertEqual(json.loads(bad.stdout)["benchmark"]["mismatches"][0]["unit"],"New York")
