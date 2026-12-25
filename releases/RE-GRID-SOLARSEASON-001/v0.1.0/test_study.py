import unittest,tempfile,subprocess,sys,json,zipfile,shutil,calendar
from pathlib import Path
from fractions import Fraction as F
import study as s
ROOT=Path(__file__).resolve().parent
class Test(unittest.TestCase):
 def setUp(self):self.d=tempfile.TemporaryDirectory();self.p=Path(self.d.name)
 def tearDown(self):self.d.cleanup()
 def test_primary_exact_and_conservation_independent_integer_reference(self):
  # Independent transcription: EIA final 2024 Table 4.8.B percentages in tenths.
  cfs=[134,186,218,263,290,316,303,297,254,231,162,138];days=[31,29,31,30,31,30,31,31,30,31,30,31]
  r=s.analyze();self.assertEqual(len(r['rows']),36);self.assertEqual(r['historical_reference_hours'],8784)
  annual=0;checks=0
  for i,(cf,day)in enumerate(zip(cfs,days)):
   h=day*24;g_milli=h*cf;annual+=g_milli
   for j,e in enumerate((70,82,90)):
    x=r['rows'][3*i+j];self.assertEqual(x['month'],calendar.month_name[i+1]);self.assertEqual(x['hours'],h);self.assertEqual(F(x['published_utility_scale_pv_capacity_factor_pct']),F(cf,10));self.assertEqual(F(x['normalized_reference_ac_kwh']),F(g_milli,1000))
    self.assertEqual(F(x['direct_label_kwh']),40);self.assertEqual(F(x['conversion_input_label_kwh']),30);self.assertEqual(F(x['returned_label_kwh']),F(30*e,100));self.assertEqual(F(x['conversion_loss_kwh']),F(30*(100-e),100));self.assertEqual(F(x['unassigned_label_kwh']),F(g_milli-70000,1000))
    self.assertEqual(40000+300*e+300*(100-e)+(g_milli-70000),g_milli);self.assertEqual(F(x['exact_residual_kwh']),0);checks+=1
  self.assertEqual(checks,36);self.assertEqual(annual,2044440);self.assertEqual(F(r['normalized_reference_year_kwh']),F(204444,100));self.assertEqual(F(r['normalized_hour_weighted_capacity_factor_exact']),F(annual,8784000))
  self.assertEqual((r['highest_reference_month'],r['lowest_reference_month']),('June','January'))
  for e,a in zip((70,82,90),r['annual']):
   self.assertEqual(F(a['direct_label_kwh']),480);self.assertEqual(F(a['conversion_input_label_kwh']),360);self.assertEqual(F(a['returned_label_kwh']),F(360*e,100));self.assertEqual(F(a['conversion_loss_kwh']),F(360*(100-e),100));self.assertEqual(F(a['unassigned_label_kwh']),F(annual-840000,1000));self.assertEqual(F(a['exact_residual_kwh']),0)
  self.assertEqual(r['context_only'],{'2024_us_residential_retail_kwh_per_customer_month':865,'not_a_model_input':True})
 def test_boundary_pure_conservation(self):
  balance=s.native()
  for g in (F(70),F(701,10),F(204444,100)):
   for e in (F(0),F(7,10),F(82,100),F(9,10),F(1)):
    q=s.accounting(g,e,balance);self.assertEqual(q['conversion_input_label_kwh'],q['returned_label_kwh']+q['conversion_loss_kwh']);self.assertEqual(g,q['direct_label_kwh']+q['returned_label_kwh']+q['conversion_loss_kwh']+q['unassigned_label_kwh']);self.assertEqual(q['exact_residual_kwh'],0)
  for g,e in [(F(699,10),F(82,100)),(F(100),F(-1,10)),(F(100),F(11,10))]:
   with self.assertRaises(ValueError):s.accounting(g,e,balance)
  with self.assertRaises(ArithmeticError):s.exact(F(1,3))
 def test_native_cli_and_transport(self):
  cli=[sys.executable,'-B',str(ROOT/'study.py')]
  def run(*a):return subprocess.run(cli+list(map(str,a)),capture_output=True,text=True)
  out=self.p/'study.zip';r=run('build',out);self.assertEqual(r.returncode,0,r.stderr);self.assertEqual(run('verify',out).returncode,0);self.assertEqual(run('build',out).returncode,2)
  with zipfile.ZipFile(out)as z:
   self.assertEqual(sorted(z.namelist()),['SHA256SUMS','eia-2024-pv.csv','monthly.csv','report.json','report.txt','sources.json'])
   self.assertEqual(json.loads(z.read('report.json'))['normalized_reference_year_kwh'],'2044.44')
   self.assertEqual(z.read('eia-2024-pv.csv'),(ROOT/'data/eia-2024-pv.csv').read_bytes())
  alt=self.p/'altered.zip';alt.write_bytes(out.read_bytes()+b'extra');self.assertEqual(run('verify',alt).returncode,2)
 def test_data_manifest_and_packaging_guards(self):
  dst=self.p/'copy';shutil.copytree(ROOT,dst);m=dst/'SHA256SUMS';orig=m.read_bytes();out=self.p/'bad.zip'
  def build():return subprocess.run([sys.executable,'-OB',str(dst/'package.py'),str(out)],capture_output=True)
  d=dst/'data/eia-2024-pv.csv';b=d.read_bytes();d.write_bytes(b.replace(b'13.4',b'13.5'));self.assertEqual(subprocess.run([sys.executable,'-OB',str(dst/'study.py'),'review'],capture_output=True).returncode,2);d.write_bytes(b)
  m.write_bytes(b''.join(x for x in orig.splitlines(keepends=True)if not x.endswith(b'  study.py\n')));self.assertNotEqual(build().returncode,0);self.assertFalse(out.exists())
  m.unlink();m.mkdir();self.assertNotEqual(build().returncode,0);m.rmdir();q=dst/'saved';q.write_bytes(orig);m.symlink_to(q);self.assertNotEqual(build().returncode,0);self.assertFalse(out.exists())
if __name__=='__main__':unittest.main()
