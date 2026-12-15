from fractions import Fraction as F
import json
from pathlib import Path
import unittest
from absorptiondesk import summarize

class ExactChainTest(unittest.TestCase):
    def test_textbook(self):
        q=summarize(json.loads(Path('WALK.json').read_text()))['from_state']
        for name,m,r in [('one','3','1/4'),('two','4','1/2'),('three','3','3/4')]:
            self.assertEqual((q[name]['mean_steps'],q[name]['variance_steps'],q[name]['outcome_probabilities']['right']),(m,'8',r))
    def test_closed_form_family(self):
        for n in range(2,18):
            p=[[0]*(n+1) for _ in range(n+1)]
            p[0][0]=p[n][n]=1
            for i in range(1,n):p[i][i-1]=p[i][i+1]='1/2'
            q=summarize({'states':list(map(str,range(n+1))),'transitions':p})['from_state']
            for i in range(1,n):
                t=i*(n-i)
                result=q[str(i)]
                self.assertEqual(F(result['mean_steps']),t)
                self.assertEqual(F(result['variance_steps']),F(t*(n*n-2-2*t),3))
                self.assertEqual(F(result['outcome_probabilities'][str(n)]),F(i,n))
    def test_geometric_waiting(self):
        for den in range(2,14):
            p=F(1,den)
            q=summarize({'states':['start','end'],'transitions':[[str(1-p),str(p)],[0,1]]})['from_state']['start']
            self.assertEqual([F(q['mean_steps']),F(q['variance_steps'])],[1/p,(1-p)/(p*p)])
    def test_reject_closed_class(self):
        with self.assertRaisesRegex(ValueError,'x, y'):
            summarize(json.loads(Path('CLOSED.json').read_text()))
    def test_reject_inexact_row(self):
        with self.assertRaisesRegex(ValueError,'sum exactly'):
            summarize({'states':['x','y'],'transitions':[['1/4','1/4'],[0,1]]})
    def test_all_absorbing(self):
        q=summarize({'states':['end'],'transitions':[[1]]})['from_state']['end']
        self.assertEqual(q,{'mean_steps':'0','variance_steps':'0','outcome_probabilities':{'end':'1'}})
