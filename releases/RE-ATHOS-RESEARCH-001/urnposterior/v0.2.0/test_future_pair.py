import unittest
from fractions import Fraction as F
from itertools import permutations
from math import factorial
from collections import defaultdict
from future_pair import solve
from sequential_blocks import NAMES
class Tests(unittest.TestCase):
 def test_joint_labelled_reference(self):
    urns=[{"id":"A","prior":"1/3","contents":{"R":2,"B":1,"G":1}},{"id":"B","prior":"2/3","contents":{"R":1,"B":2,"G":2}}];cases=0
    for g in (0,1):
     for k in range(2):
      for i in (1,2):
       for h in range(4):
        for j in range(4):
         target="RB"[g];other="BR"[g];mass=F(0);joint=defaultdict(F);src=defaultdict(F)
         obs={"observation":{"evidence":{"urns":urns,"draws":k,"groups":[{"colors":["R"],"min":0,"max":k},{"colors":["B"],"min":0,"max":k}]},"target_groups":[0,1],"first_target":g,"first_draw":i,"remaining_horizon":2},"blocks":[{"block_draws":1,"bounds":{n:[0,1] for n in NAMES}}]}
         obs["blocks"][0]["bounds"]["first_target"]=[0,0]
         for u in urns:
          balls=[c for c,n in u["contents"].items() for _ in range(n)];p=F(u["prior"])/factorial(len(balls))
          for perm in permutations(range(len(balls))):
           s=[balls[x] for x in perm][k:]
           if len(s)<i or any(c in "RB" for c in s[:i-1]) or s[i-1]!=target:continue
           rest=s[i:]
           if rest[:1]==[target]:continue
           rest=rest[1:];a,b=rest[:h],rest[h:h+j];key=(a.count(other),b.count(other),h-len(a),j-len(b));joint[key]+=p;src[u["id"],key]+=p;mass+=p
         r=solve({"observations":obs,"future_draws":[h,j]})
         if not mass:self.assertEqual(r["status"],"hold");continue
         self.assertEqual(F(r["condition_probability"]),mass)
         got={tuple(v["other_counts"]+v["unfilled"]):F(v["probability"]) for v in r["distribution"]}
         self.assertEqual(got,{key:w/mass for key,w in joint.items()})
         for v in r["distribution"]:
          key=tuple(v["other_counts"]+v["unfilled"])
          for u,w in v["source_given_counts"].items():self.assertEqual(F(w),src[u,key]/joint[key])
         a=sum(F(x)*key[0] for key,x in got.items());b=sum(F(x)*key[1] for key,x in got.items())
         self.assertEqual(F(r["covariance"]),sum(w*key[0]*key[1] for key,w in got.items())-a*b)
         self.assertEqual(F(r["probability_both_positive"]),sum(w for key,w in got.items() if key[0] and key[1]))
         cases+=1
    print("Independent exact future-pair cases:",cases)
 def test_invalid(self):
    with self.assertRaises(ValueError):solve({"observations":{},"future_draws":[True,2]})
if __name__=="__main__":unittest.main()
