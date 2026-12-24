import unittest
from fractions import Fraction as F
from itertools import permutations
from math import factorial
from collections import defaultdict
from block_predictive import solve
class Tests(unittest.TestCase):
 def test_exact_labeled_sequences(self):
    urns=[{"id":"A","prior":"1/3","contents":{"R":2,"B":1,"G":1}},{"id":"B","prior":"2/3","contents":{"R":1,"B":2,"G":2}}]
    cases=0
    for k in range(4):
     for i in range(1,5):
      for g in (0,1):
       for h in range(5):
        target="RB"[g];other="BR"[g];mass=F(0);counts=defaultdict(F);src=defaultdict(F);joint=defaultdict(F)
        for u in urns:
         balls=[c for c,n in u["contents"].items() for _ in range(n)];n=len(balls);w=F(u["prior"])/factorial(n)
         for p in permutations(range(n)):
          seq=[balls[a] for a in p]
          if k>n or seq[:k].count("R")>min(1,k) or seq[:k].count("B")>min(1,k):continue
          tail=seq[k:]
          if len(tail)<i or any(c in "RB" for c in tail[:i-1]) or tail[i-1]!=target:continue
          mass+=w;block=tail[i:i+h];b=(block.count(target),block.count(other),block.count("G"),h-len(block))
          counts[b]+=w;src[u["id"]]+=w;joint[b,u["id"]]+=w
        doc={"observation":{"evidence":{"urns":urns,"draws":k,"groups":[{"colors":["R"],"min":0,"max":min(k,1)},{"colors":["B"],"min":0,"max":min(k,1)}]},"target_groups":[0,1],"first_target":g,"first_draw":i,"remaining_horizon":2},"block_draws":h}
        r=solve(doc)
        if mass:
          self.assertEqual(F(r["observed_event_probability_given_prior"]),mass)
          self.assertEqual({u:F(v) for u,v in r["source_posterior"].items()},{u:v/mass for u,v in src.items()})
          names=("first_target","other_target","neither","unfilled")
          self.assertEqual({tuple(row[n] for n in names):F(row["probability"]) for row in r["count_distribution"]},{b:w/mass for b,w in counts.items()})
          for row in r["count_distribution"]:
            b=tuple(row[n] for n in names)
            self.assertEqual({u:F(v) for u,v in row["source_given_counts"].items()},{u:joint[b,u]/counts[b] for u in src})
          self.assertEqual(F(r["probability_any_other"]),sum(w for b,w in counts.items() if b[1])/mass)
          self.assertEqual(F(r["probability_unfilled"]),sum(w for b,w in counts.items() if b[3])/mass)
        else:self.assertEqual(r["status"],"hold")
        cases+=1
    print("Independent labeled permutation predictive cases:",cases)
 def test_invalid(self):
    for h in (-1,1001,True,1.5):
        with self.assertRaises(ValueError):solve({"observation":{},"block_draws":h})
if __name__=="__main__":unittest.main()
