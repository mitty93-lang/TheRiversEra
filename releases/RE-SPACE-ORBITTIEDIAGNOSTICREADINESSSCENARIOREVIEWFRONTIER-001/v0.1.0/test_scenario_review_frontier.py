import random,itertools,unittest
from scenario_review_frontier import frontier
from scenario_weighted_cover import least_review_cost
class Exact(unittest.TestCase):
 def test_independent_global_subsets(self):
  rng=random.Random(4259)
  for _ in range(800):
   n=rng.randrange(1,10);p={i:rng.randrange(1,15) for i in range(n)}
   rows=[set(rng.sample(range(n),rng.randrange(1,n+1))) for _ in range(rng.randrange(18))]
   table=[]
   for size in range(n+1):
    entries=[(sum(p[j] for j in ids),ids) for ids in itertools.combinations(range(n),size) if all(set(ids)&r for r in rows)]
    if entries:
     c,ids=min(entries)
     if not table or c<table[-1][1]:table.append((size,c,ids))
   actual=frontier(rows,p)
   self.assertEqual(actual,tuple(table))
   self.assertEqual((actual[-1][1],actual[-1][2]),least_review_cost(rows,p))
 def test_independent_groups(self):
  r=[{3*i,3*i+j} for i in range(20) for j in (1,2)]
  p={3*i+j:(8 if j==0 else 2) for i in range(20) for j in range(3)}
  tab=frontier(r,p)
  self.assertEqual([(n,c) for n,c,_ in tab],[(20+i,160-4*i) for i in range(21)])
