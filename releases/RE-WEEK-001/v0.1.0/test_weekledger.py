import json
import subprocess
import sys
import unittest
from datetime import date,timedelta
from weekledger import convert,from_week,to_week

class Tests(unittest.TestCase):
    def test_published_example(self):
        self.assertEqual(convert("1995-01-01")["week_date"],"1994-W52-7")
    def test_complete_leap_cycle(self):
        start=date(2000,1,1)
        for i in range(146097):
            d=start+timedelta(days=i)
            got=to_week(d)
            self.assertEqual(got,tuple(d.isocalendar()))
            self.assertEqual(from_week(*got),d)
    def test_boundaries(self):
        for s in ("1600-01-01","9900-12-31","2020-12-31","2021-01-01"):
            self.assertEqual(convert(convert(s)["week_date"])["calendar_date"],s)
    def test_invalid(self):
        for s in ("2021-W53-1","2021-W00-1","2020-W01-8","1900-02-29","2020-1-01"):
            with self.assertRaises(ValueError): convert(s)
    def test_cli(self):
        v=json.loads(subprocess.check_output([sys.executable,"-B","weekledger.py","1995-01-01","2020-W53-4"]))
        self.assertEqual(v[1]["calendar_date"],"2020-12-31")
