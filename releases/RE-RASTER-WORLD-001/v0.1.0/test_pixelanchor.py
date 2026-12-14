from fractions import Fraction as F
from pathlib import Path
import unittest
from pixelanchor import parse,report

class TestAnchor(unittest.TestCase):
    def test_gdal_golden(self):
        data=Path('GDAL-EXAMPLE.wld').read_text()
        q=report(parse(data),3,2,[(F(440750),F(3751290)),(F(440719),F(3751320))])
        self.assertEqual(q['outer_corners_xy'],
            [['440720','3751320'],['440900','3751320'],['440900','3751200'],['440720','3751200']])
        self.assertEqual(q['pixel_area_square_map_units'],'3600')
        self.assertEqual(q['center_to_outer_origin_xy'],['-30','30'])
        self.assertEqual(q['world_points'][0]['pixel_center_index'],['0','0'])
        self.assertFalse(q['world_points'][1]['inside_outer_edges'])
    def test_rotated_exact_against_forward_construction(self):
        # Independent forward generation over 13x13 half-integer probes.
        a,d,b,e,c,f=map(F,(3,2,-4,1,13,-7))
        t=parse('3\n2\n-4\n1\n13\n-7')
        positions=[(F(i,2),F(j,2)) for i in range(-5,8) for j in range(-5,8)]
        q=report(t,3,3,[(c+col*a+row*b,f+col*d+row*e) for col,row in positions])
        self.assertEqual([v['pixel_center_index'] for v in q['world_points']],
                         [[str(col),str(row)] for col,row in positions])
        self.assertEqual(q['outer_corners_xy'][0],['27/2','-17/2'])
    def test_proper_edge_inclusion(self):
        q=report(parse('1\n0\n0\n-1\n0\n0'),1,1,[(F(-1,2),F(1,2)),(F(-51,100),F(1,2))])
        self.assertEqual([x['inside_outer_edges'] for x in q['world_points']],[True,False])
    def test_exponent_decimal(self):
        self.assertEqual(parse('1e-3\n0\n0\n2.5\n-1.\n+.5'),(F(1,1000),0,0,F(5,2),-1,F(1,2)))
    def test_reject_singular(self):
        with self.assertRaisesRegex(ValueError,'singular'):parse(Path('SINGULAR.wld').read_text())
    def test_reject_lengths_nonfinite_and_dimensions(self):
        for s in ('0\n','nan\n0\n0\n1\n0\n0','1e100\n0\n0\n1\n0\n0'):
            with self.assertRaises(ValueError): parse(s)
        with self.assertRaisesRegex(ValueError,'width'):report(parse('1\n0\n0\n1\n0\n0'),0,1)
