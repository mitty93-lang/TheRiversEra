import csv,json,subprocess,sys,unittest
from pathlib import Path
from countybalance import reconcile
a=Path('illinois-county-2024.csv').read_bytes()
b=Path('illinois-state-2024.csv').read_bytes()
def check(x=a,y=b):return reconcile(x,'17',2020,2024,y)
class Counts(unittest.TestCase):
    def test_exact_official_totals(self):
        r=check()
        self.assertEqual(r['state_totals'],[12799088,12710158])
        self.assertEqual(r['state_reference_totals'],r['county_sums'])
        self.assertTrue(r['reconciled'])
        self.assertEqual((r['counties'],r['growing_counties'],r['declining_counties']),(102,15,87))
        self.assertEqual(r['state_change'],-88930)
    def test_independent_population_and_ranking(self):
        reader=csv.reader(a.decode('latin-1').splitlines()); names=next(reader)
        x,y=(names.index('POPESTIMATE'+k) for k in ('2020','2024'))
        county=[row for row in reader if row[0]=='050']
        self.assertEqual(check()['county_sums'],[sum(int(row[i]) for row in county) for i in (x,y)])
        self.assertEqual(check()['county_details'][0],dict(fips='17031',county='Cook County',start=5267072,end=5182617,change=-84455))
    def test_lost_and_duplicate_rows(self):
        rows=a.splitlines(keepends=True);first=next(v for v in rows if v.startswith(b'050,'))
        result=check(a.replace(first,b'',1))
        self.assertFalse(result['reconciled']);self.assertEqual(result['counties'],101)
        self.assertTrue(all(x<0 for x in result['county_minus_state']))
        with self.assertRaisesRegex(ValueError,'duplicate county'):check(a+first)
    def test_inconsistent_reference(self):
        r=check(a,b.replace(b'12710158',b'12710159'))
        self.assertFalse(r['reconciled']);self.assertFalse(r['reference_matches_state'])
        self.assertEqual(r['county_minus_state'],[0,0])
    def test_no_reference_and_missing_state(self):
        self.assertIsNone(check(a,None)['reference_matches_state'])
        with self.assertRaisesRegex(ValueError,'requires official state'):check(b''.join(v for v in a.splitlines(keepends=True) if not v.startswith(b'040,')))
    def test_vintage_columns(self):
        with self.assertRaisesRegex(ValueError,'required columns'):reconcile(a,'17',2020,2025,b)
    def test_cli(self):
        r=subprocess.check_output([sys.executable,'-B','countybalance.py','illinois-county-2024.csv','17','2020','2024','--reference','illinois-state-2024.csv'])
        self.assertEqual(json.loads(r),json.loads(Path('EXAMPLE-RESULT.json').read_text()))
