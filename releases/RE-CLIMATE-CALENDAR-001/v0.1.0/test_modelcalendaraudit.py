from datetime import date,timedelta
import json,unittest
from pathlib import Path
from modelcalendaraudit import audit
class CalendarTest(unittest.TestCase):
    def test_cf_invalid_gregorian_day(self):
        with self.assertRaisesRegex(ValueError,'origin'):
            audit(json.loads(Path('INVALID.json').read_text()))
    def test_golden(self):
        self.assertEqual(audit(json.loads(Path('EXAMPLE.json').read_text())),json.loads(Path('EXAMPLE-RESULT.json').read_text()))
    def test_noleap_independent_grid(self):
        current=date(1999,1,1)
        out=[]
        while len(out)<1800:
            if (current.month,current.day)!=(2,29):out.append(current.isoformat())
            current+=timedelta(days=1)
        self.assertEqual(audit({'calendar':'noleap','units':'days since 1999-01-01','offsets':list(range(1800))})['dates'],out)
    def test_allleap_year_boundary(self):
        self.assertEqual(audit({'calendar':'all_leap','units':'days since 2001-02-28','offsets':[0,1,2,307,308]})['dates'],
            ['2001-02-28','2001-02-29','2001-03-01','2001-12-31','2002-01-01'])
