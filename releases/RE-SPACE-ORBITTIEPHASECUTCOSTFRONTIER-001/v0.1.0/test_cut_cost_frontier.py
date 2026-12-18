from itertools import combinations
from random import Random
import unittest
from cut_cost_frontier import solve
def literal(P,C):
 n=len(P);arcs=[[i%n for i in range(a,b)] for a,b in zip(C,(*C[1:],C[0]+n))]
 return max(sum(P[t] for t in arc if t>=j) for arc in arcs for j in arc)
class Tests(unittest.TestCase):
 def test_independent(self):
  R=Random(20201218);checks=0
  for n in range(2,9):
   for _ in range(8):
    P=[R.randrange(1,10) for _ in range(n)];C=sorted(R.sample(range(n),R.randrange(1,n+1)))
    F=[R.randrange(10) if i in C else None for i in range(n)];K=R.randrange(1,len(C)+1)
    pairs=set()
    for k in range(1,K+1):
     for cuts in combinations(C,k):
      pairs.add((sum(F[i] for i in cuts),literal(P,cuts)));checks+=1
    want=sorted(x for x in pairs if not any(y!=x and y[0]<=x[0] and y[1]<=x[1] for y in pairs))
    got=solve(P,F,K)
    self.assertEqual(want,sorted((q['installation_fee'],q['worst_reading_cost']) for q in got))
    for q in got:
     self.assertEqual(q['worst_reading_cost'],literal(P,q['cuts']))
     self.assertEqual(q['installation_fee'],sum(F[i] for i in q['cuts']))
  print(f"56 profiles / {checks} direct cut sets")
 def test_worked(self):
  self.assertEqual([(q['installation_fee'],q['worst_reading_cost']) for q in solve([4,4,1,1],[1,1,1,9],2)],[(10,5),(2,6),(1,10)])
