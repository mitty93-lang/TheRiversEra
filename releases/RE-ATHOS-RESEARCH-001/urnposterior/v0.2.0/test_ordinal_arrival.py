import unittest
from fractions import Fraction as F
from itertools import permutations
from math import factorial
from collections import defaultdict
from ordinal_arrival import solve
from sequential_blocks import NAMES
class Test(unittest.TestCase):
 def test_direct_permutations(self):
    urns=[{"id":"A","prior":"1/3","contents":{"R":2,"B":1,"G":1}},{"id":"B","prior":"2/3","contents":{"R":1,"B":2,"G":2}}];cases=0
    for g in (0,1):
     for k in range(2):
      for i in (1,2):
       observations={"observation":{"evidence":{"urns":urns,"draws":k,"groups":[{"colors":["R"],"min":0,"max":k},{"colors":["B"],"min":0,"max":k}]},"target_groups":[0,1],"first_target":g,"first_draw":i,"remaining_horizon":2},"blocks":[{"block_draws":1,"bounds":{a:[0,1] for a in NAMES}}]}
       observations["blocks"][0]["bounds"]["first_target"]=[0,0]
       target="RB"[g];other="BR"[g]
       for ordinal in range(1,4):
        for h in range(5):
         mass=F(0);hist=defaultdict(F);src=defaultdict(F)
         for u in urns:
          balls=[c for c,n in u["contents"].items() for _ in range(n)];w=F(u["prior"])/factorial(len(balls))
          for perm in permutations(range(len(balls))):
           s=[balls[x] for x in perm][k:]
           if len(s)<i or any(t in "RB" for t in s[:i-1]) or s[i-1]!=target:continue
           rest=s[i:]
           if rest[:1]==[target]:continue
           rest=rest[1:];hits=[j for j,t in enumerate(rest,1) if t==other]
           if len(hits)<ordinal:key=("insufficient",None)
           elif hits[ordinal-1]>h:key=("pending",None)
           else:key=("arrival",hits[ordinal-1])
           mass+=w;hist[key]+=w;src[u["id"],key]+=w
         r=solve({"observations":observations,"ordinal":ordinal,"horizon":h})
         if not mass:self.assertEqual(r["status"],"hold");continue
         self.assertEqual(F(r["condition_probability"]),mass)
         got={(v["state"],v["draw"]):F(v["probability"]) for v in r["distribution"]}
         self.assertEqual(got,{k:w/mass for k,w in hist.items()})
         for z in r["distribution"]:
          key=(z["state"],z["draw"])
          for u,w in z["source_posterior"].items():self.assertEqual(F(w),src[u,key]/hist[key])
         self.assertEqual(sum(got.values()),1);cases+=1
    print("Exact labelled ordinal-arrival cases:",cases)
 def test_invalid(self):
    with self.assertRaises(ValueError):solve({"observations":{},"ordinal":0,"horizon":2})
if __name__=="__main__":unittest.main()
