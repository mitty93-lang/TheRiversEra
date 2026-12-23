import unittest,json,subprocess,sys
from fractions import Fraction as F
from test_heat_retention import MAT
from heat_sequence import sequence
from heat_retention import solve
def s(w,r,c=20,d=10):
    return {"minutes":720,"net_w":w,"retention":r,"charge_limit_w":c,"delivery_limit_w":d}
class SequenceTest(unittest.TestCase):
    def test_independent_paths(self):
        count=0
        for initial in range(0,541,30):
            for r in [0,.5,.75,1]:
                for q in [0,.5,1]:
                    for charge in [0,5,20]:
                        for delivery in [0,4,10]:
                            days=[[s(30,r,charge),s(-10,q,d=delivery)],
                                  [s(-20,r,d=delivery),s(15,q,charge)]]
                            out=sequence({"material":MAT,"initial_wh":initial,"days":days})
                            x=F(initial);loss=a=b=spill=unmet=F(0)
                            for day in days:
                                for j in day:
                                    saved=x*F(j["retention"]);loss+=x-saved
                                    w=12*j["net_w"]
                                    if w>=0:
                                        add=min(w,12*j["charge_limit_w"],540-saved)
                                        x=saved+add;a+=add;spill+=w-add
                                    else:
                                        take=min(-w,12*j["delivery_limit_w"],saved)
                                        x=saved-take;b+=take;unmet+=-w-take
                            self.assertEqual([F(out[k]) for k in ("final_wh","retention_loss_wh","accepted_wh","delivered_wh","spilled_wh","unmet_wh")],[x,loss,a,b,spill,unmet])
                            self.assertEqual(out["days"][0]["final_wh"],out["days"][1]["initial_wh"]);count+=1
        print("Independent two-day paths:",count)
    def test_single_day_identity(self):
        day=[s(30,.9),s(-10,.8,d=8)]
        a=sequence({"material":MAT,"initial_wh":100,"days":[day]})
        b=solve({"material":MAT,"initial_wh":100,"intervals":day})
        for k in ("final_wh","retention_loss_wh","accepted_wh","delivered_wh","spilled_wh","unmet_wh"):self.assertEqual(a[k],b[k])
    def test_invalid(self):
        for days in [[],[[]],[[s(30,.99999),s(-10,1)]],[[s(30,1),s(-10,1)]]*32]:
            with self.assertRaises(ValueError):sequence({"material":MAT,"initial_wh":100,"days":days})
    def test_cli(self):
        a=subprocess.run([sys.executable,"-B","heat_sequence.py","sequence-example.json"],capture_output=True,text=True,check=True)
        self.assertEqual(json.loads(a.stdout),sequence(json.loads(__import__("pathlib").Path("sequence-example.json").read_text())))
