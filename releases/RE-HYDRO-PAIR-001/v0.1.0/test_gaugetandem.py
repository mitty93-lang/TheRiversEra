import json,subprocess,sys,unittest
from datetime import date
from decimal import Decimal
from pathlib import Path
from gaugetandem import study
l,r='01638500','01646500'
lf,rf=l+'.rdb',r+'.rdb'
a,b=Path(lf).read_bytes(),Path(rf).read_bytes()
s,e=date(2024,2,1),date(2024,2,29)
def run(x=a,y=b,allow=False):return study(x,y,l,r,s,e,allow)
def json_source():
    result={}
    for series in json.loads(Path('USGS-DUAL-SITE.json').read_bytes())['value']['timeSeries']:
        assert series['variable']['unit']['unitCode']=='ft3/s'
        site=series['sourceInfo']['siteCode'][0]['value']
        result[site]={row['dateTime'][:10]:(Decimal(row['value']),row['qualifiers']) for row in series['values'][0]['value']}
    return result
class GaugeTests(unittest.TestCase):
    def test_all_official_fields(self):
        source=json_source();out=run()
        self.assertEqual((out['expected_days'],out['paired_days'],out['excluded_days']),(29,29,0))
        for row in out['observations']:
            x,y=(source[k][row['date']] for k in (l,r))
            self.assertEqual((row['left_flow_cfs'],row['left_qualifiers']),x)
            self.assertEqual((row['right_flow_cfs'],row['right_qualifiers']),y)
        delta=[n[0]-source[l][d][0] for d,n in source[r].items()]
        self.assertAlmostEqual(out['paired_mean_right_minus_left_cfs'],float(sum(delta)/29),places=6)
        self.assertAlmostEqual(out['mean_absolute_difference_cfs'],float(sum(map(abs,delta))/29),places=6)
    def test_signed(self):
        self.assertEqual(run()['greatest_absolute_difference'],dict(date='2024-02-01',right_minus_left_cfs=6000))
        self.assertTrue(any(x['paired_delta_cfs']<0 for x in run()['observations']))
    def test_estimated(self):
        altered=a.replace(b'2024-02-01\t28600\tA',b'2024-02-01\t28600\tA,e')
        out=run(altered)
        self.assertEqual((out['paired_days'],out['observations'][0]['left_status']),(28,'estimated'))
        self.assertIsNone(out['observations'][0]['paired_delta_cfs'])
        out=run(altered,allow=True)
        self.assertEqual((out['paired_days'],out['paired_days_with_estimates']),(29,1))
    def test_provisional_never_paired(self):
        out=run(a.replace(b'2024-02-01\t28600\tA',b'2024-02-01\t28600\tP,e'),allow=True)
        self.assertEqual(out['observations'][0]['left_status'],'not-approved')
        self.assertEqual(out['paired_days'],28)
    def test_absent_and_null(self):
        x=b''.join(v for v in a.splitlines(keepends=True) if b'\t2024-02-01\t' not in v)
        self.assertEqual(run(x)['observations'][0]['left_status'],'absent')
        out=run(a.replace(b'2024-02-01\t28600',b'2024-02-01\t-999999'))
        self.assertEqual(out['observations'][0]['left_status'],'missing-value')
        self.assertIsNone(out['observations'][0]['left_flow_cfs'])
    def test_duplicate_wrong_site_unknown_qualifier(self):
        with self.assertRaisesRegex(ValueError,'duplicate'):
            run(a+next(v for v in a.splitlines(keepends=True) if b'\t2024-02-01\t' in v))
        with self.assertRaisesRegex(ValueError,'station'):run(b,a)
        out=run(a.replace(b'2024-02-01\t28600\tA',b'2024-02-01\t28600\tA,z'))
        self.assertEqual(out['observations'][0]['left_status'],'unrecognized-qualifier')
    def test_cli(self):
        o=subprocess.check_output([sys.executable,'-B','gaugetandem.py',lf,l,rf,r,str(s),str(e)])
        self.assertEqual(json.loads(o),json.loads(Path('EXAMPLE-RESULT.json').read_text()))
