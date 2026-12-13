# SPDX-License-Identifier: MIT
import csv, io, itertools, json, subprocess, sys
import unittest
from decimal import Decimal as D
from thermalharvest import accumulate, instant, number

HEADER="date,tmin_f,tmax_f\n"
def calc(s,th="20",end="2026-05-04",base="50",cap="86"):
    return accumulate(csv.DictReader(io.StringIO(HEADER+s)),instant("2026-05-01"),instant(end),D(base),D(cap),D(th))

class HeatTest(unittest.TestCase):
    def test_nws_worked(self):
        self.assertEqual(calc("2026-05-01,43,89\n")["daily"][0][1],"18")
    def test_umn_worked(self):
        self.assertEqual(calc("2026-05-01,48,66\n")["daily"][0][1],"8")
    def test_official_range(self):
        r=calc("2026-05-02,40,45\n2026-05-01,92,96\n")
        self.assertEqual([x[1] for x in r["daily"][:2]],["36","0"])
    def test_exact_decimal_threshold(self):
        r=calc("2026-05-01,50.1,50.3\n",th=".2")
        self.assertEqual(r["exact_crossing"],"2026-05-01")
    def test_exhaustive_extreme_completions(self):
        prefix="2026-05-01,43,89\n2026-05-03,55,75\n"
        bounded=calc(prefix)
        completed=[]
        for second,fourth in itertools.product((50,86),repeat=2):
            r=calc(prefix+f"2026-05-02,{second},{second}\n2026-05-04,{fourth},{fourth}\n")
            completed.append(r["daily"])
        for i,row in enumerate(bounded["daily"]):
            exact=[D(x[i][2]) for x in completed]
            self.assertEqual((D(row[2]),D(row[3])),(min(exact),max(exact)))
        self.assertEqual(bounded["first_possible_crossing"],"2026-05-02")
        self.assertEqual(bounded["first_certain_crossing_by"],"2026-05-03")
        self.assertIsNone(bounded["exact_crossing"])
    def test_all_absent(self):
        r=calc("",th="1000")
        self.assertEqual(r["days_missing"],4)
        self.assertIsNone(r["first_possible_crossing"])
        self.assertEqual(r["daily"][-1][3],"144")
    def test_bad_observations(self):
        for s in ("2026-05-05,43,89\n","2026-05-01,80,70\n","2026-05-01,NaN,70\n","2026-05-01,65,70,77\n","2026-05-01,43,89\n2026-05-01,43,89\n"):
            with self.subTest(s=s), self.assertRaises(ValueError): calc(s)
    def test_bad_limits_and_date(self):
        for kw in ({"base":"86"},{"th":"0"},{"end":"2026-04-30"},{"end":"20260504"}):
            with self.subTest(kw=kw), self.assertRaises(ValueError): calc("",**kw)
        with self.assertRaises(ValueError): number("1e-7")
    def test_user_limits(self):
        self.assertEqual(calc("2026-05-01,43,89\n",base="45",cap="75")["daily"][0][1],"15")
    def test_cli(self):
        cmd=[sys.executable,"-B","thermalharvest.py","example.csv","--start","2026-05-01","--end","2026-05-04","--threshold","40"]
        r=json.loads(subprocess.check_output(cmd))
        self.assertEqual(r["daily"][-1],["2026-05-04","15","41","77"])
        self.assertEqual(r["first_possible_crossing"],"2026-05-03")
        self.assertEqual(r["first_certain_crossing_by"],"2026-05-04")
        p=subprocess.run(cmd[:-1]+["0"],capture_output=True)
        self.assertEqual(p.returncode,2)
        self.assertFalse(p.stdout)
