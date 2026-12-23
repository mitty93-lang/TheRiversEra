import unittest
from itertools import combinations,product
from interval_index import solve
class Tests(unittest.TestCase):
 def test_filtered_reference(self):
    cases=holds=0
    for n in range(1,7):
      choices=[(0,n),(0,0),(1,min(n,2))]
      for c in product(range(2),repeat=n):
       for k in range(n+1):
        for b in product(choices,repeat=2):
          subsets=[list(s) for s in combinations(range(n),k) if all(lo<=sum(c[i]==j for i in s)<=hi for j,(lo,hi) in enumerate(b))]
          d={"colors":list(c),"k":k,"bounds":[list(x) for x in b]}
          if not subsets:
            with self.assertRaises(ValueError):solve(d|{"rank":0})
            holds+=1;continue
          for r in sorted({0,len(subsets)//2,len(subsets)-1}):
            a=solve(d|{"rank":r});self.assertEqual(a,solve(d|{"subset":subsets[r]}));self.assertEqual(a["count"],len(subsets));self.assertEqual(a["subset"],subsets[r]);cases+=1
    print("Independent filtered interval cases:",cases,"infeasible:",holds)
 def test_large(self):
    c=[i%4 for i in range(128)];d={"colors":c,"bounds":[[4,12]]*4,"k":32};a=solve(d|{"rank":0});m=a["count"]//2
    r=solve(d|{"rank":m});self.assertEqual(solve(d|{"subset":r["subset"]})["rank"],m)
if __name__=="__main__":unittest.main()
