import unittest,itertools,json
from fractions import Fraction as F
from pathlib import Path
from heat_reserve import reserve
H=Path(__file__).resolve().parent
M=json.loads((H/"reserve-example.json").read_text())["material"]
def row(w,r,lim):
 return {"minutes":720,"net_w":w,"retention":r,"charge_limit_w":lim,"delivery_limit_w":lim}
def oracle(x,days,target):
 for day in days:
  for s in day:
   x*=F(str(s["retention"]));w=F(s["net_w"])*12;c=F(s["charge_limit_w"])*12;d=F(s["delivery_limit_w"])*12
   if w>=0:x=min(F(540),x+min(w,c))
   else:
    if -w>d or -w>x:return False
    x+=w
 return x>=target
class Test(unittest.TestCase):
 def test_exact_threshold(self):
  d=json.loads((H/"reserve-example.json").read_text())
  r=reserve(d);self.assertEqual(r["minimum_initial_wh"],"200");self.assertEqual(r["threshold_final_wh"],"60")
 def test_sampled_independent_forward(self):
  count=0
  for w1,w2,r1,r2,lim,target in itertools.product((-20,0,10),(-10,0,15),(0,.5,1),(.5,1),(10,20),(0,60)):
   days=[[row(w1,r1,lim),row(w2,r2,lim)]]
   z=reserve({"material":M,"days":days,"terminal_reserve_wh":target})
   for x in map(F,range(0,541,30)):
    actual=oracle(x,days,target);pred=z["status"]=="feasible" and x>=F(z["minimum_initial_wh"])
    self.assertEqual(actual,pred,(days,target,x,z));count+=1
  print("Independent forward service cases:",count)
 def test_multi_day(self):
  days=[[row(10,1,20),row(-5,1,20)] ,[row(-10,.5,20),row(0,1,20)]]
  z=reserve({"material":M,"days":days,"terminal_reserve_wh":60});self.assertEqual(z["minimum_initial_wh"],"300");self.assertTrue(oracle(F(300),days,F(60)));self.assertFalse(oracle(F(299),days,F(60)))
