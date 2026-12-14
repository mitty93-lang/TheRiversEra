import csv, io, json, subprocess, sys, unittest
from datetime import date
from decimal import Decimal
from pathlib import Path
from fluxchron import analyze, FIELDS
p=Path('gfz-may2024.csv');start=date(2024,5,9);end=date(2024,5,14)
def run(raw=None,level='5'):
    return analyze(p.read_bytes() if raw is None else raw,start,end,Decimal(level))
def alter(day,key,value):
    out=io.StringIO();w=csv.DictWriter(out,fieldnames=FIELDS);w.writeheader()
    for row in csv.DictReader(io.StringIO(p.read_text())):
        if row['date']==day:row[key]=value
        w.writerow(row)
    return out.getvalue().encode()
class Events(unittest.TestCase):
    def test_modern(self):
        r=run(); self.assertEqual(r['known_kp_intervals'],48); self.assertFalse(r['gaps'])
        self.assertEqual(r['episodes'][0],dict(first_start='2024-05-10T15:00Z',last_start='2024-05-12T03:00Z',intervals=13,peak_kp=9))
    def test_1957_printed_control(self):
        raw=Path('gfz-sept1957.csv').read_bytes()
        d=date(1957,9,13);r=analyze(raw,d,d,Decimal(5))
        self.assertEqual(r['days'][0]['reported_daily_ap'],160)
        self.assertEqual(r['days'][0]['computed_daily_ap'],160)
        self.assertEqual(r['episodes'][0]['peak_kp'],8.667)
        self.assertEqual(r['episodes'][0]['intervals'],6)
    def test_daily_disagreement(self):
        r=run(alter('2024-05-11','daily_ap','270'))
        self.assertEqual(r['ap_mismatches'],[dict(date='2024-05-11',reported=270,computed=271)])
    def test_gap(self):
        r=run(alter('2024-05-11','kp1','-1'))
        self.assertEqual(r['gaps'],[dict(start='2024-05-11T00:00Z',reason='missing-kp')])
        self.assertEqual(r['episodes'][0]['intervals'],3)
    def test_provisional(self):
        r=run(alter('2024-05-11','definitive','0'))
        self.assertEqual(r['gaps'],[dict(date='2024-05-11',reason='not-definitive')])
        self.assertEqual(r['known_kp_intervals'],40)
    def test_threshold_validation(self):
        self.assertEqual(len(run(level='9')['episodes']),2)
        with self.assertRaises(ValueError): run(level='1.2')
    def test_cli(self):
        s=subprocess.check_output([sys.executable,'-B','fluxchron.py',str(p),str(start),str(end)],text=True)
        self.assertEqual(json.loads(s),json.loads(Path('EXAMPLE-RESULT.json').read_text()))
