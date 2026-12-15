from fractions import Fraction as F
import json,random,unittest
from pathlib import Path
from catchuniform import review
class UniformityTests(unittest.TestCase):
    def test_published(self):
        r=review(json.loads(Path('EXAMPLE.json').read_text()))['zones']['published_demo']
        self.assertEqual((r['mean'],r['lower_quarter_mean'],r['du_low_quarter_percent']),('49/2','16','3200/49'))
    def test_relative_overall_variation(self):
        r=review({'zones':{'a':[1,2,3,4],'b':[5]*4}})['zones']
        self.assertEqual(r['a']['christiansen_percent'],'60')
        self.assertEqual(r['b']['christiansen_percent'],'100')
    def test_independent_deviation_identity(self):
        rng=random.Random(190)
        for _ in range(200):
            v=[rng.randrange(1,100) for _ in range(16)];s=sum(v)
            g=review({'zones':{'a':v}})['zones']['a']
            excess=sum(max(0,16*x-s) for x in v)
            self.assertEqual(F(g['christiansen_percent']),100*(1-F(2*excess,16*s)))
    def test_zero_and_incomplete_rejection(self):
        for v in ([0,0,0,0],[1,2,3,4,5],[0,None,1,2]):
            with self.assertRaises(ValueError):review({'zones':{'a':v}})
