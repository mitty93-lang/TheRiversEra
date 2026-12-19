import itertools,random,unittest
from scenario_cover import minimum_cover
from scenario_weighted_cover import least_review_cost
class Exact(unittest.TestCase):
 def test_independent_reference(self):
  rng=random.Random(28211)
  for _ in range(900):
   n=rng.randrange(1,10); prices={i:rng.randrange(1,14) for i in range(n)}
   rows=[set(rng.sample(range(n),rng.randrange(1,n+1))) for j in range(rng.randrange(19))]
   expect=min((sum(prices[i] for i in p),len(p),p) for size in range(n+1) for p in itertools.combinations(range(n),size) if all(set(p)&q for q in rows))
   self.assertEqual(least_review_cost(rows,prices),(expect[0],expect[2]))
   self.assertEqual(least_review_cost(rows,{i:1 for i in range(n)})[1],minimum_cover(rows))
 def test_priority_reversal(self):
  rows=({0,1},{0,2})
  self.assertEqual(minimum_cover(rows),(0,))
  self.assertEqual(least_review_cost(rows,{0:8,1:2,2:2}),(4,(1,2)))
  self.assertEqual(least_review_cost(rows,{0:4,1:2,2:2}),(4,(0,)))
