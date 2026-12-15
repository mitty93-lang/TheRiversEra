from itertools import product
import unittest,json
from pathlib import Path
from partitionwitness import audit
class PartitionTests(unittest.TestCase):
    def test_dlmf(self):
        self.assertEqual(audit(json.loads(Path('EXAMPLE.json').read_text())),json.loads(Path('EXAMPLE-RESULT.json').read_text()))
        self.assertEqual([audit({'total':n,'parts':list(range(1,11)),'distinct':False})['count'] for n in range(11)],[1,1,2,3,5,7,11,15,22,30,42])
    def test_enumerate_multiplicities(self):
        cases=0
        for n in range(17):
            for p in ([1,2,5],[2,3,7],[1,4,6],[3,5],[2,8]):
                for d in (False,True):
                    ranges=[range(1+(1 if d else n//v)) for v in p]
                    oracle=sum(sum(i*v for i,v in zip(t,p))==n for t in product(*ranges))
                    self.assertEqual(audit({'total':n,'parts':p,'distinct':d})['count'],oracle)
                    cases+=1
        self.assertEqual(cases,170)
    def test_invalid(self):
        with self.assertRaisesRegex(ValueError,'unique'):
            audit(json.loads(Path('INVALID.json').read_text()))
