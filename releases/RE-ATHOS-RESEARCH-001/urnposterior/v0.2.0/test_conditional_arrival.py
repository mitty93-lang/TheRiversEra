from fractions import Fraction as F
from itertools import permutations
from math import factorial
from collections import defaultdict
import unittest
from conditional_arrival import solve

class Tests(unittest.TestCase):
 def test_exact_permutations(self):
    urns=[{"id":"A","prior":"1/3","contents":{"R":2,"B":1,"G":1}},{"id":"B","prior":"2/3","contents":{"R":1,"B":2,"G":2}}]
    cases=0
    for k in range(5):
     for first in range(1,5):
      for g in (0,1):
       for h in range(5):
        ev=mass=exhausted=pending=F(0);hist=defaultdict(F);target="RB"[g];other="BR"[g]
        for u in urns:
         balls=[c for c,n in u["contents"].items() for _ in range(n)];n=len(balls)
         if k>n:continue
         w=F(u["prior"])/factorial(n)
         for p in permutations(range(n)):
          seq=[balls[i] for i in p]
          if seq[:k].count("R")>min(k,1) or seq[:k].count("B")>min(k,1):continue
          ev+=w;tail=seq[k:]
          if len(tail)<first or any(c in "RB" for c in tail[:first-1]) or tail[first-1]!=target:continue
          mass+=w;rest=tail[first:];j=next((j for j,c in enumerate(rest[:h],1) if c==other),None)
          if j:hist[j]+=w
          elif len(rest)<=h:exhausted+=w
          else:pending+=w
        r=solve({"evidence":{"urns":urns,"draws":k,"groups":[{"colors":["R"],"min":0,"max":min(k,1)},{"colors":["B"],"min":0,"max":min(k,1)}]},"target_groups":[0,1],"first_target":g,"first_draw":first,"remaining_horizon":h})
        if mass:
         self.assertEqual(F(r["first_observation_probability_given_evidence"]),mass/ev)
         self.assertEqual([F(x) for x in r["second_arrival_by_wait"]],[hist[j]/mass for j in range(1,h+1)])
         self.assertEqual(F(r["exhausted_without_second"]),exhausted/mass)
         self.assertEqual(F(r["remaining_without_second"]),pending/mass)
         c=sum(hist.values());self.assertEqual(r["mean_wait_given_completion"],str(sum(j*w for j,w in hist.items())/c) if c else None)
         self.assertEqual(F(r["mean_wait_capped_at_horizon"]),(sum(j*w for j,w in hist.items())+h*(mass-c))/mass)
        else:self.assertEqual(r["status"],"hold")
        cases+=1
    print("Independent exact labeled-permutation cases:",cases)
 def test_invalid(self):
    with self.assertRaises(ValueError):solve({})
if __name__=="__main__":unittest.main()
