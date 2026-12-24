import unittest
from fractions import Fraction as F
from itertools import product,permutations
from receiver_order import solve
class Tests(unittest.TestCase):
 def test_exact_exhaustive(self):
    parameters=[(F(0),F(0)),(F(1),F(0)),(F(1,2),F(1)),(F(1,3),F(1,2)),(F(3,4),F(2,3))]
    cases=perms=0
    for z,seq in product((F(-1),F(0),F(1)),product(parameters,repeat=4)):
      ch=[{"gamma":str(g),"ground_weight":str(q)} for g,q in seq]
      r=solve({"state":[0,0,str(z)],"channels":ch})
      values={}
      for order in permutations(range(4)):
        # Independently update the two diagonal occupation probabilities.
        p=(1+z)/2
        for i in order:
          g,q=seq[i];p=p*(1-g*(1-q))+(1-p)*g*q
        values[order]=2*p-1;perms+=1
      self.assertEqual(F(r["min_z"]),min(values.values()));self.assertEqual(F(r["max_z"]),max(values.values()))
      self.assertEqual(values[tuple(r["min_order"])],min(values.values()));self.assertEqual(values[tuple(r["max_order"])],max(values.values()))
      self.assertEqual(F(r["max_order_trace_distance_squared"]),(max(values.values())-min(values.values()))**2/4);cases+=1
    print("Independent ordered channel scenarios:",cases,"permutations:",perms)
 def test_invalid_and_identity(self):
    with self.assertRaises(ValueError):solve({"state":[0,0,0],"channels":[]})
    r=solve({"state":[1,0,0],"channels":[{"gamma":0,"ground_weight":1},{"gamma":0,"ground_weight":0}]})
    self.assertEqual(r["z_width"],"0")
if __name__=="__main__":unittest.main()
