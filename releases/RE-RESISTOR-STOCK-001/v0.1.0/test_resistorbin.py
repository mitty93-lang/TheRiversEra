from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path
import unittest
from resistorbin import solve

class BenchTest(unittest.TestCase):
    def test_hand_golden(self):
        v=solve(json.loads(Path('STOCK.json').read_text()))
        self.assertEqual((v['candidates_checked'],v['within_budget']),(16,1))
        self.assertEqual(v['recommendations'][0],{'topology':'series','part_ids':['R33','R68'],
                         'nominal_ohms':'10100','min_ohms':'9999','max_ohms':'10201',
                         'worst_error_pct':'201/100','meets_budget':True})
    def test_independently_reference_corners(self):
        for r,s,t,u in product((100,220,330),(150,270,560),(1,5),(1,2)):
            x={'id':'A','ohms':r,'tolerance_pct':t,'count':1}
            y={'id':'B','ohms':s,'tolerance_pct':u,'count':1}
            v=solve({'parts':[x,y],'target_ohms':110,'budget_pct':5},25)
            for k,formula in [('series',lambda a,b:a+b),('parallel',lambda a,b:1/(1/a+1/b))]:
                alternatives=[formula(r*F(100+m*t,100),s*F(100+n*u,100)) for m,n in product((-1,1),repeat=2)]
                got=next(q for q in v['recommendations'] if q['topology']==k)
                self.assertEqual([F(got['min_ohms']),F(got['max_ohms'])],[min(alternatives),max(alternatives)])
    def test_quantity(self):
        p={'id':'X','ohms':220,'tolerance_pct':1,'count':1}
        x={'parts':[p],'target_ohms':110,'budget_pct':1}
        self.assertEqual(solve(x)['within_budget'],0)
        p['count']=2
        self.assertEqual(solve(x)['within_budget'],1)
        self.assertEqual(solve(x)['recommendations'][0]['topology'],'parallel')
    def test_empty_stock_explicit(self):
        x={'parts':[{'id':'X','ohms':100,'tolerance_pct':0,'count':0}],'target_ohms':100,'budget_pct':0}
        self.assertEqual(solve(x)['recommendations'],[])
    def test_budget_exact_boundary(self):
        x={'parts':[{'id':'X','ohms':100,'tolerance_pct':1,'count':1}],'target_ohms':100,'budget_pct':1}
        self.assertEqual(solve(x)['within_budget'],1)
    def test_duplicate_id_invalid(self):
        p={'id':'X','ohms':100,'tolerance_pct':0,'count':1}
        with self.assertRaisesRegex(ValueError,'duplicate'): solve({'parts':[p,p],'target_ohms':100,'budget_pct':0})
