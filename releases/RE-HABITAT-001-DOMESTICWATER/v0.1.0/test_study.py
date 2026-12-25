import io,json,tempfile,subprocess,sys,zipfile
from fractions import Fraction as F
from itertools import product
from pathlib import Path
from unittest import TestCase,mock
from study import study,bundle,enc,sha,components,DATA_PIN
RAW=Path("USGS-NATIONAL-2010-2015.json").read_bytes()
def call(a):return subprocess.run([sys.executable,"-B","study.py",*a],capture_output=True)
class LedgerTests(TestCase):
 def test_source_and_historical(self):
  self.assertEqual(sha(RAW),"456dd423474ec129a325b414c391091ad3939eba228fc3acb35ef6598be86157")
  r=study(RAW);self.assertEqual(enc(r),Path("EXPECTED.json").read_bytes())
  p,P,q,Q=map(F,("312.6","325.0","27.3","26.6"))
  # Direct algebra independent of the implementation's two path average.
  pop=(P-p)*(q/p+Q/P)/2;rate=(Q/P-q/p)*(P+p)/2
  z=r["arithmetic_decomposition_billion_gal_day"];self.assertEqual(F(z["population_component"]),pop);self.assertEqual(F(z["rate_component"]),rate);self.assertEqual(pop+rate,F("-0.7"))
  self.assertEqual([F(w["implied_gpcd"])for w in r["rows"]],[q*1000/p,Q*1000/P]);self.assertEqual(F(r["liters_per_us_gallon"]),F("3.785411784"))
  self.assertTrue(all(w["reported_interval_intersects_implied"]for w in r["rows"]))
  self.assertTrue(r["decline_robust_to_printed_rounding"]);self.assertEqual(list(map(F,r["rounding_total_change_interval"])),[F("-0.8"),F("-0.6")])
  expected_min=F("26.55")*1000/F("325.05")-F("27.35")*1000/F("312.55")
  expected_max=F("26.65")*1000/F("324.95")-F("27.25")*1000/F("312.65")
  self.assertEqual(list(map(F,r["rounding_rate_change_interval"])),[expected_min,expected_max])
 def test_independent_algebra(self):
  n=0
  for p,q,P,Q in product(map(F,("1","3/2","2","5/2")),repeat=4):
   x=components(p,q,P,Q)
   pop=(P-p)*(q/p+Q/P)/2;rate=(Q/P-q/p)*(P+p)/2
   self.assertEqual(x["population_component"],pop);self.assertEqual(x["rate_component"],rate);self.assertEqual(x["total_change"],Q-q);n+=1
  self.assertEqual(n,256)
  r=study(RAW);cols=[[],[],[]]
  for p,q,P,Q in product(map(F,("312.55","312.65")),map(F,("27.25","27.35")),map(F,("324.95","325.05")),map(F,("26.55","26.65"))):
   cols[0].append((P-p)*(q/p+Q/P)/2);cols[1].append((Q/P-q/p)*(P+p)/2);cols[2].append(Q-q)
  self.assertEqual(r["corner_count"],16)
  for k,vals in zip(("population_component","rate_component","total_change"),cols):self.assertEqual(list(map(F,r["corner_component_observed_ranges"][k])),[min(vals),max(vals)])
 def test_archive(self):
  b=bundle(RAW);self.assertEqual(b,Path("EXAMPLE-PACKET.zip").read_bytes())
  with zipfile.ZipFile(io.BytesIO(b))as z:
   self.assertEqual(set(z.namelist()),{"USGS-NATIONAL-2010-2015.json","report.json","summary.csv","SHA256SUMS"})
   self.assertEqual(z.read("USGS-NATIONAL-2010-2015.json"),RAW);self.assertIn(b"2015,325,133/5,82",z.read("summary.csv"))
 def test_wrong_source_and_cli(self):
  for b in (RAW+b" ",b"{}",RAW.replace(b"27.3",b"27.4")):
   with self.assertRaises(ValueError):study(b)
  with tempfile.TemporaryDirectory()as t:
   p=Path(t)/"x.zip";a="USGS-NATIONAL-2010-2015.json"
   self.assertEqual(call(["report",a]).stdout,enc(study(RAW)))
   self.assertEqual(call(["export",a,str(p)]).returncode,0);self.assertEqual(call(["verify",a,str(p)]).returncode,0);self.assertEqual(call(["export",a,str(p)]).returncode,2)
   p.write_bytes(p.read_bytes()+b"x");self.assertEqual(call(["verify",a,str(p)]).returncode,2)
   changed=Path(t)/"changed.json";changed.write_bytes(RAW+b" ");self.assertEqual(call(["report",str(changed)]).returncode,2)
   symlink=Path(t)/"source.json";symlink.symlink_to(Path(a).resolve());self.assertEqual(call(["report",str(symlink)]).returncode,2)
   with mock.patch("study.LIMIT",16):
    with self.assertRaises(ValueError):bundle(RAW)
