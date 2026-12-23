import unittest,random
from fractions import Fraction as F
from heat_retention import solve
from heatbuffer import Material,run_day
MAT={"mass_kg":10,"min_c":20,"transition_c":24,"max_c":28,"solid_cp_j_kg_k":1800,"liquid_cp_j_kg_k":1800,"latent_j_kg":180000}
class Test(unittest.TestCase):
 def test_legacy_identity(self):
    rng=random.Random(1650)
    for j in range(64):
      w=[rng.randint(-20,20) for _ in range(6)];s=[{"minutes":240,"net_w":x,"retention":1,"charge_limit_w":1000,"delivery_limit_w":1000} for x in w];initial=rng.randint(0,540)
      a=solve({"material":MAT,"initial_wh":initial,"intervals":s});b=run_day(Material.parse(MAT),"minutes,net_w\n"+"\n".join(f"240,{x}" for x in w),initial)
      for x,y in [("final_wh","final_wh"),("accepted_wh","accepted_charge_wh"),("delivered_wh","delivered_wh"),("spilled_wh","spill_wh"),("unmet_wh","unmet_wh")]:self.assertAlmostEqual(float(F(a[x])),b[y])
 def test_independent_hand_paths(self):
    count=0
    for x in range(0,541,20):
      for save in [0,.5,1]:
        for charge in [0,5,10]:
          s=[{"minutes":720,"net_w":30,"retention":save,"charge_limit_w":charge,"delivery_limit_w":10},{"minutes":720,"net_w":-10,"retention":save,"charge_limit_w":10,"delivery_limit_w":5}]
          a=solve({"material":MAT,"initial_wh":x,"intervals":s})
          e1=min(F(540),F(x)*F(save)+12*charge);e2=max(F(0),e1*F(save)-60)
          self.assertEqual(F(a["final_wh"]),e2);self.assertEqual(F(a["retention_loss_wh"]),(F(x)+e1)*(1-F(save)));count+=1
    print("Independent hand recurrence paths:",count)
