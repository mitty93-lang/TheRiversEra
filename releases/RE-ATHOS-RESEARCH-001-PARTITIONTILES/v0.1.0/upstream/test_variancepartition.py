from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
import json, random, unittest
from variancepartition import audit
class Partition(unittest.TestCase):
    def test_nist_study(self):
        r=audit(json.loads(Path('EXAMPLE.json').read_text()))
        self.assertEqual([x['mean'] for x in r['groups'].values()],['267/50','193/25','214/25'])
        self.assertEqual(round(float(F(r['ss_between'])),3),27.897)
        self.assertEqual(round(float(F(r['ss_within'])),3),17.452)
        self.assertEqual(round(float(F(r['ss_total'])),3),45.349)
    def test_pairwise_oracle(self):
        rng=random.Random(41)
        for _ in range(150):
            groups={str(j):[10**18+rng.randrange(-9,10) for k in range(rng.randrange(1,8))] for j in range(3)}
            rows=[x for v in groups.values() for x in v]
            ss=lambda v:F(sum((x-y)**2 for x,y in combinations(v,2)),len(v))
            r=audit(groups)
            self.assertEqual(F(r['ss_total']),ss(rows))
            self.assertEqual(F(r['ss_within']),sum(ss(v) for v in groups.values()))
    def test_zero_and_invalid(self):
        self.assertIsNone(audit({'a':[1,1],'b':[1]})['between_share'])
        with self.assertRaises(ValueError):audit({'a':[1],'b':[]})
