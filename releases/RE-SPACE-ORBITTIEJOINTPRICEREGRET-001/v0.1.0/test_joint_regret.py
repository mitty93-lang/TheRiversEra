from itertools import combinations
from random import Random
import unittest
from joint_regret import solve


def literal(P,C):
 n=len(P[0]);bands=[[j%n for j in range(a,b)] for a,b in zip(C,(*C[1:],C[0]+n))]
 return [max(sum(p[t] for t in g if t>=j) for g in bands for j in g) for p in P]


class Tests(unittest.TestCase):
 def test_exhaustive(self):
  R=Random(1201218);N=0
  for n in range(2,9):
   for j in range(9):
    P=[[R.randrange(1,12) for _ in range(n)] for k in range(R.randrange(2,5))]
    C=sorted(R.sample(range(n),R.randrange(1,n+1)));K=R.randrange(1,len(C)+1)
    V=[literal(P,c) for c in combinations(C,K)];N+=len(V)
    floor=list(map(min,zip(*V)))
    F=[(max(v),max(x-y for x,y in zip(v,floor))) for v in V]
    a=solve(P,C,K)
    self.assertEqual(floor,a['scenario_optima'])
    for key,opt in [('minimax_peak',min(F)),('minimax_regret',min(F,key=lambda x:x[::-1]))]:
     z=a[key];zv=literal(P,z['cuts'])
     self.assertEqual((z['worst_bill'],z['regret']),opt)
     self.assertEqual((max(zv),max(x-y for x,y in zip(zv,floor))),opt)
  print(f"63 literal scenario menus / {N} exhaustive common cut sets")
 def test_worked(self):
  a=solve([[8,1,2,10,4],[3,9,6,6,4],[8,4,9,9,10]],list(range(5)),2)
  self.assertEqual(a['scenario_optima'],[13,15,21])
  self.assertEqual((a['minimax_peak']['worst_bill'],a['minimax_peak']['regret']),(21,3))
  self.assertEqual((a['minimax_regret']['worst_bill'],a['minimax_regret']['regret']),(22,1))
