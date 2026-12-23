from itertools import combinations,product
from collections import defaultdict
import unittest
from quota_index import solve
class Tests(unittest.TestCase):
 def test_exact_filtered_lexicographic(self):
    cases=0
    for n in range(8):
      for colors in product(range(2),repeat=n):
        groups=defaultdict(list)
        for k in range(n+1):
          for subset in combinations(range(n),k):groups[tuple(sum(colors[i]==j for i in subset) for j in range(2))].append(list(subset))
        for q,subsets in groups.items():
          for r,s in enumerate(subsets):
            a=solve({"colors":list(colors),"quotas":list(q),"rank":r});b=solve({"colors":list(colors),"quotas":list(q),"subset":s})
            self.assertEqual(a,b);self.assertEqual(a["count"],len(subsets));self.assertEqual(a["subset"],s);self.assertEqual(a["rank"],r);cases+=1
    print("Independent filtered lexicographic subsets:",cases)
 def test_large_and_invalid(self):
    c=[i%4 for i in range(512)];q=[64,62,60,58];a=solve({"colors":c,"quotas":q,"rank":0});m=a["count"]//2;b=solve({"colors":c,"quotas":q,"rank":m});self.assertEqual(solve({"colors":c,"quotas":q,"subset":b["subset"]})["rank"],m)
    for d in [{"colors":[0],"quotas":[2],"rank":0},{"colors":[0],"quotas":[1],"rank":1},{"colors":[0,1],"quotas":[1,0],"subset":[1]}]:
      with self.assertRaises(ValueError):solve(d)
if __name__=="__main__":unittest.main()
