from fractions import Fraction as F
from itertools import permutations
from math import factorial
from collections import defaultdict
import unittest
from sequential_blocks import solve,NAMES
class Tests(unittest.TestCase):
 def test_sequential_labeled(self):
    urns=[{"id":"A","prior":"1/3","contents":{"R":2,"B":1,"G":1}},{"id":"B","prior":"2/3","contents":{"R":1,"B":2,"G":2}}];cases=0
    for k in range(3):
     for i in range(1,4):
      for g in (0,1):
       for h in range(3):
        for j in range(3):
         blocks=[{"block_draws":h,"bounds":{n:[0,h] for n in NAMES}},{"block_draws":j,"bounds":{n:[0,j] for n in NAMES}}]
         blocks[0]["bounds"]["other_target"]=[min(h,1),h]
         blocks[1]["bounds"]["unfilled"]=[0,0]
         target="RB"[g];other="BR"[g];mass=[F(0)]*3;hist=defaultdict(F);nxt=defaultdict(F)
         for urn in urns:
          balls=[c for c,n in urn["contents"].items() for _ in range(n)];w=F(urn["prior"])/factorial(len(balls))
          for perm in permutations(range(len(balls))):
           t=[balls[p] for p in perm]
           if k>len(t) or t[:k].count("R")>min(k,1) or t[:k].count("B")>min(k,1):continue
           r=t[k:]
           if len(r)<i or any(c in "RB" for c in r[:i-1]) or r[i-1]!=target:continue
           mass[0]+=w;rest=r[i:]
           for at,b in enumerate(blocks,1):
             q=b["block_draws"];block=rest[:q];counts=(block.count(target),block.count(other),block.count("G"),q-len(block));rest=rest[q:]
             if not all(b["bounds"][n][0]<=v<=b["bounds"][n][1] for n,v in zip(NAMES,counts)):break
             mass[at]+=w
           else:
             hist[urn["id"],rest.count(target),rest.count(other),rest.count("G")]+=w;nxt["unfilled" if not rest else "first_target" if rest[0]==target else "other_target" if rest[0]==other else "neither"]+=w
         doc={"observation":{"evidence":{"urns":urns,"draws":k,"groups":[{"colors":["R"],"min":0,"max":min(k,1)},{"colors":["B"],"min":0,"max":min(k,1)}]},"target_groups":[0,1],"first_target":g,"first_draw":i,"remaining_horizon":2},"blocks":blocks}
         r=solve(doc)
         if mass[2]:
           self.assertEqual(F(r["combined_probability_given_prior"]),mass[2])
           self.assertEqual([F(x["conditional_probability"]) for x in r["timeline"]],[mass[1]/mass[0],mass[2]/mass[1]])
           self.assertEqual({(x["urn"],x["remaining_first"],x["remaining_other"],x["remaining_neither"]):F(x["probability"]) for x in r["remaining_inventory"]},{k:w/mass[2] for k,w in hist.items()})
           self.assertEqual({n:F(r["next_draw"][n]) for n in NAMES},{n:nxt[n]/mass[2] for n in NAMES})
         else:
           self.assertEqual(r["status"],"hold")
           if mass[0]:self.assertEqual(r["first_impossible_block"],1 if not mass[1] else 2)
         cases+=1
    print("Independent sequential block cases:",cases)
 def test_invalid(self):
    with self.assertRaises(ValueError):solve({"observation":{},"blocks":[]})
if __name__=="__main__":unittest.main()
