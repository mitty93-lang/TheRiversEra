import itertools,unittest,random
from scenario_cover import minimum_cover
class Exact(unittest.TestCase):
 def oracle(self,rows,U):
  return next(p for n in range(U+1) for p in itertools.combinations(range(U),n) if all(set(p)&q for q in rows))
 def test_every_small_family(self):
  U=3
  sets=[set(x) for k in range(1,U+1) for x in itertools.combinations(range(U),k)]
  for b in itertools.product((False,True),repeat=len(sets)):
   q=[s for s,keep in zip(sets,b) if keep]
   self.assertEqual(minimum_cover(q),self.oracle(q,U))
 def test_seeded_families(self):
  rng=random.Random(18371)
  for _ in range(600):
   U=rng.randrange(1,10)
   rows=[set(rng.sample(range(U),rng.randrange(1,U+1))) for k in range(rng.randrange(21))]
   self.assertEqual(minimum_cover(rows),self.oracle(rows,U))
  self.assertEqual(minimum_cover([{0},{0,1},{1,2},{3,4}]),(0,1,3))
  with self.assertRaises(ValueError):minimum_cover([set()])
