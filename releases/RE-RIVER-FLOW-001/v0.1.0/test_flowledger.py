from datetime import date
from decimal import Decimal
from pathlib import Path
import json, subprocess, sys, tempfile, unittest
from flowledger import report
p=Path('potomac.rdb')
s,e=date(2024,1,1),date(2024,1,31)
site='01646500'
class FlowTest(unittest.TestCase):
    def mod(self,snip,replacement):
        temp=tempfile.TemporaryDirectory(); self.addCleanup(temp.cleanup)
        x=Path(temp.name)/'data'; x.write_text(p.read_text().replace(snip,replacement)); return x
    def test_reference(self):
        r=report(p,site,s,e)
        self.assertEqual(r['approved_days'],31)
        self.assertAlmostEqual(r['approved_mean_cfs'],688460/31,places=6)
        self.assertAlmostEqual(r['complete_interval_volume_acre_ft'],float(Decimal(59482944000)/43560),places=6)
    def test_rolling(self):
        values=[int(x.split()[3]) for x in p.read_text().splitlines() if x.startswith('USGS')]
        candidates=[sum(values[i:i+7]) for i in range(25)]
        r=report(p,site,s,e)
        self.assertEqual(r['eligible_rolling_windows'],25)
        self.assertAlmostEqual(r['lowest_rolling_mean']['cfs'],min(candidates)/7,places=6)
        self.assertEqual(r['lowest_rolling_mean']['end_date'],f'2024-01-{candidates.index(min(candidates))+7:02}')
    def test_peak(self):
        self.assertEqual(report(p,site,s,e)['highest_daily_mean'],{'date':'2024-01-11','cfs':68600})
    def test_provisional(self):
        r=report(self.mod('2024-01-04\t6050\tA','2024-01-04\t6050\tP'),site,s,e)
        self.assertEqual(r['gaps'],[{'date':'2024-01-04','reason':'not-approved'}])
        self.assertIsNone(r['complete_interval_volume_acre_ft'])
        self.assertEqual(r['eligible_rolling_windows'],21)
    def test_missing_and_duplicate(self):
        line='USGS\t01646500\t2024-01-04\t6050\tA\n'
        self.assertEqual(report(self.mod(line,''),site,s,e)['gaps'][0]['reason'],'missing')
        with self.assertRaisesRegex(ValueError,'duplicate'):
            report(self.mod(line,line*2),site,s,e)
    def test_no_station(self):
        r=report(p,'12345678',s,e)
        self.assertIsNone(r['approved_mean_cfs']); self.assertEqual(len(r['gaps']),31)
    def test_nonnumeric_and_bounds(self):
        with self.assertRaisesRegex(ValueError,'invalid flow'): report(self.mod('2024-01-04\t6050','2024-01-04\tNaN'),site,s,e)
        with self.assertRaises(ValueError): report(p,site,e,s)
    def test_cli(self):
        v=subprocess.check_output([sys.executable,'-B','flowledger.py','potomac.rdb',site,str(s),str(e)],text=True)
        self.assertEqual(json.loads(v),json.loads(Path('EXAMPLE-RESULT.json').read_text()))
