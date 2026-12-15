from fractions import Fraction as F
from itertools import permutations
import unittest
from triangletransfer import compute
class TransferTest(unittest.TestCase):
    def test_reconstruction_and_affine_reproduction(self):
        field=lambda x,y: 7*x-5*y+2
        cases=0
        for base in ((-3,3),(0,0),(5,-2)):
            x,y=base
            for ap in permutations(((x,y),(x+2,y-1),(x+3,y+4))):
                for i in range(11):
                    for j in range(11-i):
                        ws=[F(i,10),F(j,10),F(10-i-j,10)]
                        p=[sum(q[k]*w for q,w in zip(ap,ws)) for k in range(2)]
                        a=compute({'vertices':[list(q) for q in ap],'values':[field(*q) for q in ap],'queries':[list(map(str,p))]})['queries'][0]
                        self.assertEqual(a['weights'],list(map(str,ws)))
                        self.assertEqual(a['value'],str(field(*p)))
                        self.assertEqual(a['status'],'inside' if min(ws)>0 else 'boundary')
                        cases+=1
        self.assertEqual(cases,1188)
    def test_outside_withholds_value(self):
        a=compute({'vertices':[[0,0],[1,0],[0,1]],'values':[0,0,1],'queries':[[1,1]]})
        self.assertEqual(a['queries'][0]['status'],'outside')
        self.assertIsNone(a['queries'][0]['value'])
    def test_degenerate(self):
        with self.assertRaisesRegex(ValueError,'degenerate'):
            compute({'vertices':[[0,0],[1,1],[2,2]],'values':[0,0,1],'queries':[]})
