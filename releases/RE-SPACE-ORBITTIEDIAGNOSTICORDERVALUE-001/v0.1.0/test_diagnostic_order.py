from itertools import product,permutations
import unittest
from diagnostic_order import compare
def oracle(cost,tests,budget):
 def strategies(S,L,B,fixed):
  out=[]
  for j in range(len(cost[0])):
   values=[cost[i][j] for i in S]
   if all(v is not None for v in values):out.append(max(values))
  for k in (L[:1] if fixed else L):
   p,obs=tests[k]
   if p>B:continue
   groups=[S&set(g) for g in obs]
   outcomes=[strategies(g,tuple(i for i in L if i!=k),B-p,fixed) for g in groups if g]
   out.extend(p+max(vals) for vals in product(*outcomes))
  return out
 L=tuple(range(len(tests)));S=set(range(len(cost)))
 x=min(strategies(S,L,budget,False),default=None)
 y=[(v,p) for p in permutations(L) if (v:=min(strategies(S,p,budget,True),default=None)) is not None]
 return x,min(y,default=None)
class Exact(unittest.TestCase):
 def test_literal(self):
  count=0
  for seed,budget in product(range(16),range(5)):
   C=tuple(tuple(None if (i+2*j+seed)%11==0 else(3*i+5*j+seed*i*j)%13 for j in range(3)) for i in range(4))
   T=((1,((0,1),(2,3))),(1,((0,),(1,2,3))),(1+seed%2,((2,),(0,1,3))))
   self.assertEqual(compare(C,T,budget),oracle(C,T,budget))
   count+=1
  print(count,"independent literal full ordering and policy-tree cases")
