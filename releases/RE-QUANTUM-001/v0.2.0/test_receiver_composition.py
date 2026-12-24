import unittest
from fractions import Fraction as F
from itertools import product
from receiver_composition import solve
from test_receiver_contraction import rho,channel,matmul,distance_sq
class Tests(unittest.TestCase):
 def test_independent_sequence(self):
    states=[(0,0,0),(1,0,0),(0,1,0),(0,0,1),(0,0,-1),(F(1,3),F(-2,3),F(1,3))]
    pars=list(product((F(0),F(1,4),F(3,4),F(1)),(F(0),F(2,5),F(1))))
    count=0
    for v,a,b,c in product(states,pars,pars,pars):
        seq=(a,b,c);out=solve({"state":list(map(str,v)),"channels":[{"gamma":str(g),"ground_weight":str(q)} for g,q in seq]})
        m=rho(v);rev=rho(v)
        for g,q in seq:m=channel(m,float(g),float(q))
        for g,q in reversed(seq):rev=channel(rev,float(g),float(q))
        self.assertAlmostEqual(float(F(out["output_z"])),(m[0][0]-m[1][1]).real,places=11)
        self.assertAlmostEqual(float(F(out["output_transverse_squared"])),4*abs(m[0][1])**2,places=11)
        mm=matmul(m,m);self.assertAlmostEqual(float(F(out["output_purity"])),(mm[0][0]+mm[1][1]).real,places=11)
        self.assertAlmostEqual(float(F(out["order_trace_distance_squared"])),distance_sq(m,rev),places=11)
        gamma=F(out["effective_gamma"]);q=F(out["effective_ground_weight"]) if out["effective_ground_weight"] else F(1,2);eq=channel(rho(v),float(gamma),float(q))
        self.assertAlmostEqual(distance_sq(m,eq),0,places=11);count+=1
    print("Independent three-channel Kraus sequence cases:",count)
 def test_invalid(self):
    for ch in ([],[{"gamma":True,"ground_weight":0}],[{"gamma":0,"ground_weight":2}]):
      with self.assertRaises(ValueError):solve({"state":[0,0,0],"channels":ch})
if __name__=="__main__":unittest.main()
