from itertools import product
from fractions import Fraction as F
from random import Random
import unittest
from reserveenvelope import solve
def reach(net):
    cap=sum(-x for x in net if x<0)
    for size in range(cap+1):
      for start in range(size+1):
       states={start}
       for d in net:states={j for s in states for j in range(min(size,s+d)+1)}
       if start in states:return size
    return None
class Tests(unittest.TestCase):
 def test_uncertainty_oracle(self):
    rng=Random(1940)
    for _ in range(144):
      n=rng.randint(1,4);d=[rng.randint(-1,3) for _ in range(n)];w=[rng.randint(0,2) for _ in range(n)]
      budget=rng.randint(0,2*n);r=solve(dict(steps=[list(z) for z in zip(d,w)],budget=str(F(budget,2))))
      caps=[reach([2*x-y*z for x,y,z in zip(d,w,v)]) for v in product(range(3),repeat=n) if sum(v)<=budget]
      self.assertEqual(r['robust_feasible'],None not in caps)
      if r['robust_feasible']:self.assertEqual(F(r['required_capacity_wh']),F(max(caps),2))
 def test_wrapped_witness(self):
    r=solve(dict(steps=[[-1,2],[8,1],[-1,4]],budget='3/2'))
    self.assertEqual((r['required_capacity_wh'],r['binding_window']['wraps']),('7',True))
    self.assertEqual(r['adverse_allocation'],['1/2','0','1'])
 def test_invalid_and_zero(self):
    self.assertEqual(solve(dict(steps=[[0,1]],budget=0))['required_capacity_wh'],'0')
    self.assertFalse(solve(dict(steps=[[0,1]],budget=1))['robust_feasible'])
    with self.assertRaises(ValueError):solve(dict(steps=[[0,-1]],budget=1))
