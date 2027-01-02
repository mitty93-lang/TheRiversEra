# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
if __name__ == '__main__':
    import sys
    print('Adam Joseph Rivers — CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/NULLIFY',file=sys.stderr)
import unittest
from main import solve
class Timing(unittest.TestCase):
    def test_selector(self):
        from itertools import product
        words=[''.join(bits) for bits in product('01',repeat=3)]
        data=dict(rows=words,labels=[int(w[int(w[2])]) for w in words],gaps=[[2,4,3],[5,1,2]],service=[1,4,0],reads=2,recalls=1,slots=2)
        self.assertEqual(solve(data),dict(lifetime=None))
        self.assertEqual(solve(dict(data,recalls=0)),dict(lifetime=None))
        self.assertIsNone(solve(dict(data,slots=1))['lifetime'])
        self.assertEqual(solve(dict(data,reads=3)),dict(lifetime=0))
