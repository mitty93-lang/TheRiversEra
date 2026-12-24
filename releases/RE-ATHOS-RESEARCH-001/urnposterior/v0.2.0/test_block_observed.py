from fractions import Fraction as F
from itertools import permutations
from math import factorial
from collections import defaultdict
import unittest
from block_observed import solve,NAMES
class Tests(unittest.TestCase):
 def test_interval_observation(self):
    urns=[{"id":"A","prior":"1/3","contents":{"R":2,"B":1,"G":1}},{"id":"B","prior":"2/3","contents":{"R":1,"B":2,"G":2}}];cases=0
    for k in range(3):
     for i in range(1,4):
      for g in (0,1):
       for h in range(4):
        for opt in (0,1):
         bounds={n:[0,h] for n in NAMES}
         bounds["other_target"]=[0,0] if opt==0 else [min(1,h),h];bounds["unfilled"]=[0,0] if opt==1 else [0,h]
         target="RB"[g];other="BR"[g];m=F(0);w0=F(0);joint=defaultdict(F);nxt=defaultdict(F)
         for urn in urns:
          balls=[c for c,n in urn["contents"].items() for _ in range(n)];w=F(urn["prior"])/factorial(len(balls))
          for perm in permutations(range(len(balls))):
           t=[balls[p] for p in perm]
           if k>len(t) or t[:k].count("R")>min(1,k) or t[:k].count("B")>min(1,k):continue
           r=t[k:]
           if len(r)<i or any(c in "RB" for c in r[:i-1]) or r[i-1]!=target:continue
           w0+=w;block=r[i:i+h];counts=(block.count(target),block.count(other),block.count("G"),h-len(block))
           if not all(bounds[n][0]<=v<=bounds[n][1] for n,v in zip(NAMES,counts)):continue
           m+=w;rest=r[i+h:];joint[urn["id"],rest.count(target),rest.count(other),rest.count("G")]+=w
           nxt["unfilled" if not rest else "first_target" if rest[0]==target else "other_target" if rest[0]==other else "neither"]+=w
         doc={"observation":{"evidence":{"urns":urns,"draws":k,"groups":[{"colors":["R"],"min":0,"max":min(k,1)},{"colors":["B"],"min":0,"max":min(k,1)}]},"target_groups":[0,1],"first_target":g,"first_draw":i,"remaining_horizon":2},"block_draws":h,"bounds":bounds}
         out=solve(doc)
         if m:
          self.assertEqual(F(out["conditional_block_probability"]),m/w0);self.assertEqual(F(out["combined_probability_given_prior"]),m)
          self.assertEqual({(r["urn"],r["remaining_first"],r["remaining_other"],r["remaining_neither"]):F(r["probability"]) for r in out["remaining_inventory"]},{k:v/m for k,v in joint.items()})
          self.assertEqual({n:F(out["next_draw"][n]) for n in NAMES},{n:nxt[n]/m for n in NAMES})
         else:self.assertEqual(out["status"],"hold")
         cases+=1
    print("Independent observed block cases:",cases)
 def test_invalid(self):
    with self.assertRaises(ValueError):solve({"observation":{},"block_draws":2,"bounds":{n:[0,3] for n in NAMES}})
if __name__=="__main__":unittest.main()
