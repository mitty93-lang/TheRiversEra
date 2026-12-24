import json,subprocess,sys,unittest
from itertools import product
from fractions import Fraction as F
from pathlib import Path
from scenario_workbook import workbook
D=Path(__file__).parent
def model(profile,p=20,e=2):
 return dict(water=dict(days=4,crew=1,per_crew=10,potable_capacity=50,initial_potable=p,reserve=5,waste_capacity=20,initial_waste=10,yield_fraction=".9",throughput=14),generation_kwh=list(profile),base_kwh=1,recycler_kwh=1,capacity_kwh=3,initial_kwh=e,terminal_kwh=1,charging_efficiency=1,discharging_efficiency=1)
def independent(c,bits):
 a,b,e=F(c["water"]["initial_potable"]),F(10),F(c["initial_kwh"]);trail=[];ok=True
 for g,on in zip(c["generation_kwh"],bits):
    used=min(b,14) if on else 0;a=min(50,a+F(9,10)*used)-10;b=min(20,b-used+10);e=min(3,e+g-1-on)
    ok&=a>=5 and e>=0;trail.append((a,e))
 return ok and e>=1,e,trail
class Cases(unittest.TestCase):
 def test_independent_joint_reference(self):
    for profile in product((1,3),repeat=4):
      a=model(profile);b=model(profile[::-1],30,0);cs=[a,b]
      possibilities=[]
      for bits in product((0,1),repeat=4):
       r=[independent(c,bits) for c in cs]
       if all(x[0] for x in r):possibilities.append((sum(bits),-min(x[1] for x in r),[i+1 for i,on in enumerate(bits) if on]))
      result=workbook({"scenarios":[{"name":"a","model":a},{"name":"b","model":b}]})
      self.assertEqual(result["common_feasible_calendars"],len(possibilities))
      self.assertEqual(result["common_calendar"]["days"] if result["common_calendar"] else None,min(possibilities)[2] if possibilities else None)
 def test_single_matches_native(self):
    x=json.loads((D/"EXAMPLE.json").read_text());r=workbook({"scenarios":[{"name":"one","model":x}]});native=r["scenario_reports"][0]["native"]
    self.assertEqual(r["common_calendar"]["days"],list(native["recycler_on_days"]))
    self.assertEqual(r["common_calendar"]["scenario_trajectories"][0]["energy_per_day_kwh"],native["energy_per_day_kwh"])
 def test_infeasible(self):
    a=model([0,0,0,0],20,0);r=workbook({"scenarios":[{"name":"none","model":a}]});self.assertIsNone(r["common_calendar"])
 def test_invalid(self):
    with self.assertRaises(ValueError):workbook({"scenarios":[{"name":"a","model":model([1]*4)}]*2})
 def test_cli(self):
    self.assertEqual(subprocess.check_output([sys.executable,str(D/"scenario_workbook.py"),str(D/"workbook-example.json")]),(D/"WORKBOOK-EXPECTED.json").read_bytes())
