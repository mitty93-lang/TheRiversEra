import unittest,json
from itertools import product,combinations
from bisect import bisect_left
from pathlib import Path
from prefix_index import solve
from interval_index import solve as rank
class Test(unittest.TestCase):
 def test_exhaustive(self):
    cases=empty=0
    for n in range(0,7):
      bounds=[(0,n),(0,0)]+([(1,min(2,n))] if n else [])
      for c in product(range(2),repeat=n):
       for k in range(n+1):
        for b in product(bounds,repeat=2):
         feasible=[s for s in combinations(range(n),k) if all(lo<=sum(c[i]==j for i in s)<=hi for j,(lo,hi) in enumerate(b))]
         d={"colors":list(c),"bounds":[list(x) for x in b],"k":k}
         for m in range(k+1):
          for p in combinations(range(n),m):
           expected=[i for i,s in enumerate(feasible) if s[:m]==p];lo=bisect_left(feasible,p)
           r=solve(d|{"prefix":list(p)})
           self.assertEqual((r["start_rank"],r["stop_rank"],r["total_count"]),(lo,lo+len(expected),len(feasible)))
           self.assertEqual(expected,list(range(lo,lo+len(expected))))
           cases+=1;empty+=not expected
    print("Independent exact prefix ranges:",cases,"empty:",empty)
 def test_large_partition(self):
    d={"colors":[i%4 for i in range(128)],"bounds":[[4,12]]*4,"k":32}
    whole=solve(d|{"prefix":[]});p=rank(d|{"rank":whole["total_count"]//2})["subset"][:4]
    r=solve(d|{"prefix":p});self.assertGreater(r["prefix_count"],0)
    self.assertEqual(rank(d|{"rank":r["start_rank"]})["subset"][:4],p)
    self.assertEqual(rank(d|{"rank":r["stop_rank"]-1})["subset"][:4],p)
    self.assertLessEqual(r["start_rank"],whole["total_count"]//2)
 def test_invalid(self):
    d={"colors":[0,1],"bounds":[[0,2],[0,2]],"k":1}
    for p in ([1,0],[2],[True],[0,1],None):
     with self.assertRaises(ValueError):solve(d|{"prefix":p})
if __name__=="__main__":unittest.main()
