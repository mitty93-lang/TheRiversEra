import csv,unittest
from pathlib import Path
from rainmonth import audit
class RainTest(unittest.TestCase):
    def test_exact_official_csv_crosscheck(self):
        m=audit(Path('OHARE-JAN2024.dly').read_text())['months'][0]
        with open('NOAA-CONTROL.csv') as f:expected=list(csv.reader(f))
        actual=[[d['date'].replace('-',''),str(d['tenths_mm']),d['measurement_flag'],d['quality_flag'],d['source_flag']] for d in m['days']]
        self.assertEqual(actual,[r[1:2]+r[3:7] for r in expected])
        self.assertEqual((m['accepted_days'],m['trace_days'],m['complete_total_tenths_mm']),(31,6,890))
        self.assertEqual(max(d['tenths_mm'] for d in m['days']),236)
    def test_quality_failure_is_not_zero(self):
        text=Path('OHARE-JAN2024.dly').read_text()
        i=21+8*8+6
        x=audit(text[:i]+'X'+text[i+1:])['months'][0]
        self.assertEqual((x['accepted_days'],x['accepted_total_tenths_mm'],x['complete_total_tenths_mm']),(30,654,None))
    def test_bad_or_duplicate(self):
        with self.assertRaises(ValueError):
            audit(Path('INVALID.dly').read_text())
        with self.assertRaisesRegex(ValueError,'duplicate'):
            audit(Path('OHARE-JAN2024.dly').read_text()*2)
