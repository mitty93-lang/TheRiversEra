from datetime import timedelta
from itertools import product
from pathlib import Path
import unittest,json
from overnightstops import audit,seconds
class NightTest(unittest.TestCase):
    def test_published_times(self):
        self.assertEqual(audit(Path('EXAMPLE.csv').read_text()),json.loads(Path('EXAMPLE-RESULT.json').read_text()))
    def test_independent_offsets(self):
        for h,m,s in product(range(48),(0,17,59),(0,29,59)):
            self.assertEqual(seconds(f'{h:02d}:{m:02d}:{s:02d}'),timedelta(hours=h,minutes=m,seconds=s).total_seconds())
    def test_reversal_and_missing(self):
        a=audit('trip_id,stop_sequence,arrival_time,departure_time\nx,1,24:10:00,24:11:00\nx,2,,23:30:00')
        self.assertEqual([r['type'] for r in a['trips']['x']['findings']],['missing_time','service_time_reversal'])
    def test_invalid(self):
        with self.assertRaises(ValueError):audit(Path('INVALID.csv').read_text())
