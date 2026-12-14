import itertools
import json
from pathlib import Path
import unittest
from gridoresidue import canonical, classify, residue

class GridTest(unittest.TestCase):
    def test_golden(self):
        result=classify(json.loads(Path('SKEW.json').read_text()))
        self.assertEqual(result,{'canonical_periods':[[10,0],[4,1]],'class_count':10,
                                 'groups':[{'representative':[0,0],'point_indexes':[0,1,2,3]},
                                           {'representative':[1,0],'point_indexes':[4,5]},
                                           {'representative':[3,0],'point_indexes':[6]}]})
    def test_independent_adjugate(self):
        checks=0
        for a,b,c,d in itertools.product(range(-2,3),repeat=4):
            det=a*d-b*c
            if not det: continue
            h=canonical([[a,c],[b,d]])
            self.assertEqual(h[0]*h[1],abs(det))
            for x,y in itertools.product(range(-4,5),repeat=2):
                rx,ry=residue([x,y],*h)
                dx,dy=x-rx,y-ry
                self.assertEqual((d*dx-b*dy)%det,0)
                self.assertEqual((-c*dx+a*dy)%det,0)
                self.assertEqual((rx,ry),(residue([x+a,y+c],*h)))
                self.assertEqual((rx,ry),(residue([x+b,y+d],*h)))
                self.assertTrue(0<=rx<h[0] and 0<=ry<h[1])
                checks+=1
        self.assertEqual(checks,40176)
    def test_coset_count_and_uniqueness(self):
        for a,b,c,d in [(4,2,1,3),(-2,5,-4,3),(0,6,2,0)]:
            w,g,k=canonical([[a,c],[b,d]])
            det=abs(a*d-b*c)
            # Same modular adjugate pair if and only if two points share a coset.
            self.assertEqual(len({((d*x-b*y)%det,(-c*x+a*y)%det)
                                  for x in range(w) for y in range(g)}),det)
    def test_basis_equivalence(self):
        for original,alternate in [([[4,1],[2,3]],[[2,3],[4,1]]),
                                   ([[4,1],[2,3]],[[4,1],[10,5]]),
                                   ([[4,1],[2,3]],[[-4,-1],[2,3]])]:
            self.assertEqual(canonical(original),canonical(alternate))
    def test_singular(self):
        with self.assertRaisesRegex(ValueError,'nonzero determinant'):
            classify(json.loads(Path('SINGULAR.json').read_text()))
    def test_invalid(self):
        for x in (True,0.0,10**18+1):
            with self.assertRaises(ValueError): classify({'periods':[[1,0],[0,1]],'points':[[x,0]]})
