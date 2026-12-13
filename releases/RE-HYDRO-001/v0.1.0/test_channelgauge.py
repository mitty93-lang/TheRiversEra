import json,math,random,subprocess,sys,unittest
from pathlib import Path
from channelgauge import Channel,analyze
HERE=Path(__file__).parent
ARGS=("--bottom","1.5","--left","2","--right","2","--slope",".002","--roughness",".013","--flow","3","--bankfull","1")
class Tests(unittest.TestCase):
 def test_fhwa_4_2(self):
  c=Channel(1.5,2,2,.002,.013)
  a=analyze(c,flow=3)
  self.assertAlmostEqual(a["depth_m"],.60,delta=.01)
  self.assertAlmostEqual(a["mean_velocity_m_s"],1.85,delta=.02)
  self.assertAlmostEqual(c.discharge(.6),2.96,delta=.01)
  self.assertAlmostEqual(c.discharge(.7),4.03,delta=.01)
 def test_fhwa_4_1(self):
  r=analyze(Channel(2,2,2,.003,.02),depth=.5)
  self.assertAlmostEqual(r["area_m2"],1.5)
  self.assertAlmostEqual(r["mean_velocity_m_s"],1.36,delta=.02)
  self.assertAlmostEqual(r["discharge_m3_s"],2.0,delta=.06)
 def test_asymmetric_geometry(self):
  a,w,p=Channel(1,2,0,.002,.015).section(2)
  self.assertEqual((a,w),(6,5))
  self.assertAlmostEqual(p,3+math.sqrt(20))
 def test_critical_rectangular_closed_form(self):
  b,q=2,4
  r=analyze(Channel(b,0,0,.003,.014),flow=q)
  self.assertAlmostEqual(r["critical_depth_m"],(q*q/(9.80665*b*b))**(1/3))
 def test_seeded_roundtrip(self):
  rng=random.Random(710)
  for _ in range(100):
   c=Channel(rng.uniform(.1,5),rng.uniform(0,4),rng.uniform(0,4),rng.uniform(.0001,.08),rng.uniform(.01,.06))
   y=rng.uniform(.05,5)
   self.assertAlmostEqual(analyze(c,flow=c.discharge(y))["depth_m"],y,places=9)
 def test_triangular_dry_and_wet(self):
  c=Channel(0,2,0,.01,.04)
  a=analyze(c,depth=0)
  self.assertEqual((a["area_m2"],a["discharge_m3_s"],a["froude_number"]),(0,0,None))
  self.assertGreater(analyze(c,depth=.7)["discharge_m3_s"],0)
 def test_bankfull_negative_margin(self):
  a=analyze(Channel(2,2,2,.003,.02),depth=1.2,bankfull=1)
  self.assertAlmostEqual(a["distance_to_bank_lip_m"],-.2)
  self.assertLess(a["bankfull_discharge_m3_s"],a["discharge_m3_s"])
 def test_failure_modes(self):
  for v in ((0,0,0,.001,.02),(2,1,1,0,.02),(2,1,1,.001,float("nan"))):
   with self.assertRaises(ValueError):Channel(*v)
  with self.assertRaises(ValueError):analyze(Channel(.1,0,0,1e-9,1),flow=1e12)
  with self.assertRaises(ValueError):analyze(Channel(.1,0,0,1e-9,1),flow=1,depth=1)
 def test_cli_documented(self):
  p=subprocess.run([sys.executable,"channelgauge.py",*ARGS],cwd=HERE,text=True,capture_output=True,check=True,timeout=5)
  self.assertEqual(json.loads(p.stdout),json.loads((HERE/"EXAMPLE-RESULT.json").read_text()))
 def test_bad_cli(self):
  p=subprocess.run([sys.executable,"channelgauge.py",*ARGS,"--slope","nan"],cwd=HERE,text=True,capture_output=True,timeout=5)
  self.assertEqual((p.returncode,p.stdout),(2,""))
