import unittest
from fractions import Fraction as F
from itertools import permutations
from collections import defaultdict
from math import factorial
from ordinal_pair import solve
from sequential_blocks import NAMES
class Test(unittest.TestCase):
 def test_labelled_oracle(self):
    urns=[{"id":"A","prior":"1/3","contents":{"R":2,"B":1,"G":1}},{"id":"B","prior":"2/3","contents":{"R":1,"B":2,"G":2}}];cases=0
    for g in (0,1):
     for k in range(2):
      for t in (1,2):
       obs={"observation":{"evidence":{"urns":urns,"draws":k,"groups":[{"colors":["R"],"min":0,"max":k},{"colors":["B"],"min":0,"max":k}]},"target_groups":[0,1],"first_target":g,"first_draw":t,"remaining_horizon":2},"blocks":[{"block_draws":1,"bounds":{x:[0,1] for x in NAMES}}]}
       obs["blocks"][0]["bounds"]["first_target"]=[0,0]
       target="RB"[g];other="BR"[g]
       for a,b in ((1,2),(1,3),(2,3)):
        for h in range(5):
         hist=defaultdict(F);src=defaultdict(F);mass=F(0)
         for u in urns:
          balls=[c for c,n in u["contents"].items() for _ in range(n)];w=F(u["prior"])/factorial(len(balls))
          for perm in permutations(range(len(balls))):
           s=[balls[i] for i in perm][k:]
           if len(s)<t or any(c in "RB" for c in s[:t-1]) or s[t-1]!=target:continue
           rest=s[t:]
           if rest[:1]==[target]:continue
           rest=rest[1:];hits=[i for i,c in enumerate(rest,1) if c==other]
           x=hits[a-1] if len(hits)>=a and hits[a-1]<=h else None;y=hits[b-1] if len(hits)>=b and hits[b-1]<=h else None
           state="insufficient_first" if len(hits)<a else "insufficient_second" if len(hits)<b else "both" if y is not None else "second_pending" if x is not None else "first_pending"
           key=(state,x,y);hist[key]+=w;src[u["id"],key]+=w;mass+=w
         r=solve({"observations":obs,"ordinals":[a,b],"horizon":h})
         if not mass:self.assertEqual(r["status"],"hold");continue
         self.assertEqual(F(r["condition_probability"]),mass)
         self.assertEqual({(z["state"],*z["draws"]):F(z["probability"]) for z in r["distribution"]},{key:w/mass for key,w in hist.items()})
         for z in r["distribution"]:
          key=(z["state"],*z["draws"])
          for u,w in z["source_posterior"].items():self.assertEqual(F(w),src[u,key]/hist[key])
         cases+=1
    print("Independent exact joint ordinal cases:",cases)
 def test_invalid(self):
    with self.assertRaises(ValueError):solve({"observations":{},"ordinals":[2,2],"horizon":3})
if __name__=="__main__":unittest.main()
