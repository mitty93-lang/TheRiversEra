import unittest
from fractions import Fraction as F
from itertools import product
from pathlib import Path
from svgviewaudit import audit
class ViewTest(unittest.TestCase):
    def test_golden(self):
        a=audit(Path('EXAMPLE.svg').read_text())
        self.assertEqual(a['translation_px'],['38','-20'])
        self.assertTrue(a['letterbox'])
    def test_none(self):
        a=audit('<svg width="100" height="192px" viewBox="10,20,50,48" preserveAspectRatio="none"/>')
        self.assertEqual((a['scale'],a['translation_px']),(['2','4'],['-20','-80']))
    def test_independent_anchor_alignment(self):
        names={'Min':F(0),'Mid':F(1,2),'Max':F(1)}
        for a,b,mode,w,h in product(names,names,('meet','slice'),(25,100),(30,80)):
            q=audit(f'<svg width="{w}" height="{h}" viewBox="-10 10 50 20" preserveAspectRatio="x{a}Y{b} {mode}"/>')
            sx,sy=map(F,q['scale']); tx,ty=map(F,q['translation_px'])
            self.assertEqual(((-10+50*names[a])*sx+tx,(10+20*names[b])*sy+ty),(w*names[a],h*names[b]))
            self.assertTrue((50*sx<=w and 20*sy<=h) if mode=='meet' else (50*sx>=w and 20*sy>=h))
    def test_reject_css_layout(self):
        cases=[Path('INVALID.svg').read_text(),'<svg style="width:1em"/>','<!DOCTYPE svg><svg/>']
        for s in cases:
            with self.assertRaises(ValueError):audit(s)
