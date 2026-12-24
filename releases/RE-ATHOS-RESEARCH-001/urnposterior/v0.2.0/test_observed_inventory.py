from fractions import Fraction as F
from itertools import permutations
from math import factorial
from collections import defaultdict
import unittest
from observed_inventory import solve
class Tests(unittest.TestCase):
 def test_full_posterior(self):
    urns=[{"id":"A","prior":"1/3","contents":{"R":2,"B":1,"G":1}},{"id":"B","prior":"2/3","contents":{"R":1,"B":2,"G":2}}];cases=0
    for k in range(5):
     for i in range(1,5):
      for g in (0,1):
       for lo in range(min(k,2)+1):
        target="RB"[g];other="BR"[g];mass=F(0);hist=defaultdict(F);nxt=defaultdict(F)
        for u in urns:
         balls=[c for c,n in u["contents"].items() for _ in range(n)];n=len(balls);w=F(u["prior"])/factorial(n)
         for p in permutations(range(n)):
          seq=[balls[a] for a in p]
          if k>n or not lo<=seq[:k].count("R")<=min(k,lo+1) or seq[:k].count("B")>min(k,1):continue
          tail=seq[k:]
          if len(tail)<i or any(c in "RB" for c in tail[:i-1]) or tail[i-1]!=target:continue
          mass+=w;rest=tail[i:];hist[u["id"],rest.count(target),rest.count(other),rest.count("G")]+=w
          name="exhausted" if not rest else "first_target" if rest[0]==target else "other_target" if rest[0]==other else "neither";nxt[name]+=w
        doc={"evidence":{"urns":urns,"draws":k,"groups":[{"colors":["R"],"min":lo,"max":min(k,lo+1)},{"colors":["B"],"min":0,"max":min(k,1)}]},"target_groups":[0,1],"first_target":g,"first_draw":i,"remaining_horizon":2}
        r=solve(doc)
        if mass:
          self.assertEqual(F(r["observed_event_probability_given_prior"]),mass)
          self.assertEqual({(x["urn"],x["remaining_first"],x["remaining_other"],x["remaining_neither"]):F(x["probability"]) for x in r["joint_inventory"]},{k:v/mass for k,v in hist.items()})
          self.assertEqual({k:F(v) for k,v in r["next_draw"].items()},{k:nxt[k]/mass for k in ("first_target","other_target","neither","exhausted")})
        else:self.assertEqual(r["status"],"hold")
        cases+=1
    print("Independent labeled-permutation posterior cases:",cases)
 def test_invalid(self):
    with self.assertRaises(ValueError):solve({})
if __name__=="__main__":unittest.main()
