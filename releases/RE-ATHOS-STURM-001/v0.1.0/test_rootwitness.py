import unittest,random
from rootwitness import count
class RootTests(unittest.TestCase):
    def test_exact(self):
        self.assertEqual(count({'coefficients':[0,-1,0,1],'interval':['-3/2','3/2']})['distinct_roots'],3)
    def test_factor_oracle(self):
        rng=random.Random(69)
        for _ in range(200):
            roots=[rng.randrange(-6,7) for _ in range(6)]
            p=[1]
            for t in roots:
                z=[0]*(len(p)+1)
                for i,x in enumerate(p):z[i]-=t*x;z[i+1]+=x
                p=z
            a=rng.randrange(-6,0); b=rng.randrange(0,7)
            self.assertEqual(count({'coefficients':p,'interval':[f'{2*a-1}/2',f'{2*b+1}/2']})['distinct_roots'],len({r for r in roots if a<=r<=b}))
    def test_empty_and_endpoint(self):
        self.assertEqual(count({'coefficients':[1,0,1],'interval':[-4,4]})['distinct_roots'],0)
        with self.assertRaises(ValueError):count({'coefficients':[0,1],'interval':[0,3]})
