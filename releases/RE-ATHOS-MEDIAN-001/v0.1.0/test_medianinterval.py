from fractions import Fraction as F
import json,random,unittest
from pathlib import Path
from medianinterval import audit
class WeightedTest(unittest.TestCase):
    def test_reference_plateau(self):
        self.assertEqual(audit(json.loads(Path('EXAMPLE.json').read_text())),json.loads(Path('EXAMPLE-RESULT.json').read_text()))
    def test_independent_direct_losses(self):
        rng=random.Random(9)
        for _ in range(250):
            rows=[[rng.randint(-10,10),rng.randint(1,5)] for _ in range(10)]
            loss=lambda m:sum(w*abs(x-m) for x,w in rows)
            candidates=sorted({F(x,2) for x in range(-22,23)}|{F(x) for x,w in rows})
            best=min(map(loss,candidates));same=[x for x in candidates if loss(x)==best]
            a=audit(rows)
            self.assertEqual(list(map(F,a['minimizer_interval'])),[same[0],same[-1]])
            self.assertEqual(F(a['minimum_total_loss']),best)
    def test_merged_and_bad(self):
        self.assertEqual(audit([['1/2',2],['0.5',3],[10,1]])['minimizer_interval'],['1/2','1/2'])
        for rows in ([[1,0]],[[1,-1]]):
            with self.assertRaises(ValueError):audit(rows)
