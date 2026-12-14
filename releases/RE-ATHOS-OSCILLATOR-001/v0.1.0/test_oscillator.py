import unittest
from fractions import Fraction as Q
from oscillator import verify, step
class Oscillator(unittest.TestCase):
 def test_reference(self):self.assertEqual(verify()['ordinary_energy_delta'],'-8697/573440000')
 def test_independent_update(self):
    x,v,k,h=Q(1),Q(2),Q(3),Q(1,10)
    y,w=step(x,v,k,h)
    self.assertEqual(y,(1-k*h*h/2)*x+h*v)
    self.assertEqual(w,-k*h*(1-k*h*h/4)*x+(1-k*h*h/2)*v)
 def test_signed_reverse(self):self.assertTrue(verify(Q(-4,3),Q(5,7),Q(2),Q(1,8))['reversal_exact'])
 def test_invalid(self):
    with self.assertRaises(ValueError):verify(k=Q(-1))
    with self.assertRaises(ValueError):verify(k=Q(4),h=Q(1))
