import json,subprocess,sys,unittest
from datetime import date
from decimal import Decimal
from pathlib import Path
from curvewitness import compare,collect
p=Path('treasury-dec2024.csv');q=Path('treasury-dec2024.xml');cr=p.read_bytes();xr=q.read_bytes()
s,e=date(2024,12,1),date(2024,12,31)
class TestCurve(unittest.TestCase):
    def test_exact_real_month(self):
        v=compare(cr,xr,s,e); self.assertEqual((v['aligned_dates'],v['compared_numeric']),(21,273))
        for k in ('only_csv','only_xml','one_null','numeric_mismatches'):self.assertEqual(v[k],[])
    def test_independent_rendered_row(self):
        expected=list(map(Decimal,'4.40 4.39 4.37 4.32 4.24 4.16 4.25 4.27 4.38 4.48 4.58 4.86 4.78'.split()))
        for data,kind in ((cr,'csv'),(xr,'xml')):
            rows,months=collect(data,kind,s,e); self.assertEqual([rows[e][m] for m in sorted(months)],expected)
    def test_basis_points(self):
        v=compare(cr.replace(b',4.58,4.86,',b',4.59,4.86,',1),xr,s,e)
        self.assertEqual(v['numeric_mismatches'],[dict(date='2024-12-31',months=120,csv='4.59',xml='4.58',delta_bp='1.00')])
    def test_null_and_missing(self):
        broken=cr.replace(b',4.58,4.86,',b',,4.86,',1)
        self.assertEqual(compare(broken,xr,s,e)['one_null'],[dict(date='2024-12-31',months=120,missing='csv')])
        broken=b''.join(l for l in cr.splitlines(keepends=True) if not l.startswith(b'12/31/24'))
        self.assertEqual(compare(broken,xr,s,e)['only_xml'],['2024-12-31'])
    def test_duplicate_and_dtd(self):
        with self.assertRaisesRegex(ValueError,'duplicate date'): compare(cr+cr.splitlines(keepends=True)[1],xr,s,e)
        with self.assertRaisesRegex(ValueError,'DTD'):compare(cr,b'<!DOCTYPE foo [<!ENTITY x "10">]><foo/>',s,e)
    def test_four_digit_date_and_empty_range(self):
        v=compare(cr.replace(b'12/31/24',b'12/31/2024'),xr,s,e); self.assertEqual(v['aligned_dates'],21)
        self.assertEqual(compare(cr,xr,date(2024,12,25),date(2024,12,25))['aligned_dates'],0)
    def test_cli(self):
        v=subprocess.check_output([sys.executable,'-B','curvewitness.py',str(p),str(q),str(s),str(e)])
        self.assertEqual(json.loads(v),json.loads(Path('EXAMPLE-RESULT.json').read_text()))
