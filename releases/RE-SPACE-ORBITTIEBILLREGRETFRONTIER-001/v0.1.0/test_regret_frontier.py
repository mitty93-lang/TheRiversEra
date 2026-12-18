from itertools import combinations
from random import Random
import unittest
from regret_frontier import solve
def bill(P,C):
 n=len(P[0]);G=[[i%n for i in range(a,b)] for a,b in zip(C,(*C[1:],C[0]+n))]
 return [max(sum(p[t] for t in g if t>=j) for g in G for j in g) for p in P]
class Tests(unittest.TestCase):
 def test_direct(self):
  r=Random(1501218);count=0
  for n in range(2,9):
   for _ in range(9):
    C=sorted(r.sample(range(n),r.randrange(1,n+1)));K=r.randrange(1,len(C)+1)
    P=[[r.randrange(1,13) for j in range(n)] for s in range(r.randrange(2,5))]
    scores=[bill(P,c) for c in combinations(C,K)];count+=len(scores)
    floor=list(map(min,zip(*scores)));D={(max(b),max(x-y for x,y in zip(b,floor))) for b in scores}
    front=sorted(z for z in D if not any(u!=z and u[0]<=z[0] and u[1]<=z[1] for u in D))
    x=solve(P,C,K)
    self.assertEqual(x['scenario_floors'],floor)
    self.assertEqual([(z['worst_bill'],z['worst_regret']) for z in x['frontier']],front)
    for z in x['frontier']:self.assertEqual(bill(P,z['cuts']),z['scenario_bills'])
  print(f"63 literal menus / {count} exhaustive common cut sets")
 def test_worked(self):
  a=solve([[5,9,8,12,8,5],[1,4,9,6,6,12],[3,10,2,3,7,8],[1,3,1,3,12,8]],list(range(6)),2)
  self.assertEqual([(z['worst_bill'],z['worst_regret']) for z in a['frontier']],[(25,8),(27,7),(28,3)])
