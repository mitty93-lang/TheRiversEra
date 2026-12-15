from fractions import Fraction as F
from pathlib import Path
import json,random,unittest
from crossratiowitness import audit
class RatioTest(unittest.TestCase):
    def test_inversion_with_inf(self):
        self.assertEqual(audit(json.loads(Path('EXAMPLE.json').read_text())),json.loads(Path('EXAMPLE-RESULT.json').read_text()))
    def test_generated_projectivities(self):
        rng=random.Random(1310)
        for _ in range(200):
            q=rng.sample(range(-11,12),4)
            while True:
                a,b,c,d=[rng.randrange(-5,6) for i in range(4)]
                if a*d-b*c:break
            p=[str(F(a*x+b,c*x+d)) if c*x+d else 'inf' for x in q]
            e=F((q[0]-q[2])*(q[1]-q[3]),(q[0]-q[3])*(q[1]-q[2]))
            r=audit({'left':q,'right':p})
            self.assertEqual(r['right_cross_ratio'],str(e))
            self.assertTrue(r['projectively_consistent'])
    def test_mismatch_and_duplicate(self):
        self.assertFalse(audit({'left':[0,1,2,3],'right':[0,1,2,4]})['projectively_consistent'])
        with self.assertRaises(ValueError):audit(json.loads(Path('INVALID.json').read_text()))
