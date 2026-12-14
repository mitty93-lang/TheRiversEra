import csv,datetime as d,json,subprocess,sys,unittest
from pathlib import Path
from chronoproof import Table
p=Path('leap-seconds.list')
tab=Table(p.read_bytes())
class ChronoTest(unittest.TestCase):
    def test_iers_independent_mjd(self):
        rows=list(csv.DictReader(Path('iers-offsets.csv').read_text().splitlines()))
        self.assertEqual(len(rows),28)
        self.assertEqual(len(tab.epochs),28)
        for row,t,o in zip(rows,tab.epochs,tab.offsets):
            dt=d.date(1858,11,17)+d.timedelta(days=int(float(row['mjd'])))
            self.assertEqual(dt,d.date(*(int(row[k]) for k in ('year','month','day'))))
            self.assertEqual(t,(dt-d.date(1900,1,1)).days*86400)
            self.assertEqual(o,int(row['tai_minus_utc']))
    def test_real_insertion(self):
        v=tab.audit(Path('labels.txt').read_text().splitlines())
        self.assertEqual(v['adjacent_elapsed_ns'],['1000000000','1000000000','1'])
        self.assertEqual([x['tai'] for x in v['records'][:3]],[
            '2017-01-01T00:00:35 TAI','2017-01-01T00:00:36 TAI','2017-01-01T00:00:37 TAI'])
    def test_operational_difference(self):
        v=tab.audit(['2016-12-31T23:59:59.9Z','2017-01-01T00:00:00.1Z'])
        self.assertEqual(v['adjacent_elapsed_ns'],['1200000000'])
    def test_tamper(self):
        with self.assertRaisesRegex(ValueError,'checksum'):Table(p.read_bytes().replace(b'3692217600',b'3692217601'))
    def test_reject_fake_and_outside(self):
        for stamp in ('2020-12-31T23:59:60Z','2016-12-31T22:59:60Z','1971-12-31T23:59:59Z','2099-01-01T00:00:00Z'):
            with self.subTest(stamp=stamp),self.assertRaises(ValueError):tab.convert(stamp)
    def test_original_offset(self):
        self.assertEqual(tab.convert('1972-01-01T00:00:00Z')['tai'],'1972-01-01T00:00:10 TAI')
    def test_cli(self):
        v=subprocess.check_output([sys.executable,'-B','chronoproof.py','leap-seconds.list','--file','labels.txt'])
        self.assertEqual(json.loads(v),json.loads(Path('EXAMPLE-RESULT.json').read_text()))
