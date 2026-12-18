import unittest,itertools
from sequential_checks import optimize
def literal(cost,tests,budget):
    # No memoization: enumerate complete policy trees and list all attainable values.
    def all_cost(S,available,left):
        vals=[]
        for col in zip(*cost):
            x=[col[i] for i in S]
            if all(v is not None for v in x):vals.append(max(x))
        for k in available:
            fee,obs=tests[k]
            if fee>left:continue
            subset=[S&set(r) for r in obs]
            plans=[all_cost(x,tuple(j for j in available if j!=k),left-fee) for x in subset if x]
            vals.extend(fee+max(x) for x in itertools.product(*plans))
        return vals
    return min(all_cost(set(range(len(cost))),tuple(range(len(tests))),budget),default=None)
class Oracle(unittest.TestCase):
 def test_exact(self):
  total=0
  for seed,budget,fee in itertools.product(range(8),range(5),range(4)):
   c=tuple(tuple(None if(i+2*j+seed)%7==0 else (3*i+5*j+seed*i*j)%13 for j in range(3)) for i in range(3))
   tests=((fee,((0,1),(1,2))),(1+(seed%2),((0,2),(1,))))
   a=optimize(c,tests,budget)
   self.assertEqual(None if a is None else a[0],literal(c,tests,budget))
   total+=1
  print(total,"independent complete policy tree cases")
