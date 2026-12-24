from fractions import Fraction as F
from itertools import permutations
from math import factorial
from collections import defaultdict
import unittest
from arrival_pair import solve
class Tests(unittest.TestCase):
 def test_joint_labeled_permutation_mixture(self):
    urns=[{"id":"A","prior":"1/3","contents":{"R":2,"B":1,"G":1}},{"id":"B","prior":"2/3","contents":{"R":1,"B":2,"G":2}}];count=0
    for k in range(6):
     for h in range(1,7):
      for lo in range(min(k,2)+1):
       for ts in ((0,1),(0,2),(2,1)):
        ev=F(0);hist=defaultdict(F);e={"urns":urns,"draws":k,"groups":[{"colors":["R"],"min":lo,"max":min(k,lo+1)},{"colors":["B"],"min":0,"max":min(k,1)}]};target=["RBG"[i] for i in ts]
        for u in urns:
         balls=[c for c,n in u["contents"].items() for _ in range(n)];n=len(balls)
         if k>n:continue
         w=F(u["prior"])/factorial(n)
         for p in permutations(range(n)):
          seq=[balls[i] for i in p]
          if not lo<=seq[:k].count("R")<=lo+1 or seq[:k].count("B")>1:continue
          ev+=w;first=None
          for i,c in enumerate(seq[k:k+h],1):
           if c not in target:continue
           if first is None:first=(target.index(c),i)
           elif target.index(c)!=first[0]:hist[(*first,i)]+=w;break
        r=solve({"evidence":e,"target_groups":list(ts),"horizon":h})
        self.assertEqual(F(r["evidence_probability"]),ev)
        if ev:self.assertEqual({(x["first_target"],x["first_draw"],x["both_draw"]):F(x["probability"]) for x in r["arrivals"]["joint"]},{k:v/ev for k,v in hist.items()})
        else:self.assertIsNone(r["arrivals"])
        count+=1
    print("Independent joint labeled permutations:",count)
 def test_invalid(self):
    self.assertRaises(ValueError,solve,{})
if __name__=="__main__":unittest.main()
