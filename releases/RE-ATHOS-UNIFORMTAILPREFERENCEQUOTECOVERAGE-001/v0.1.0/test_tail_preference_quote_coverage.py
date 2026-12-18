"""Independent literal price probes and exhaustive support coverage."""
import unittest
from fractions import Fraction as F
from itertools import combinations,product
from tail_preference_quote_coverage import fixture,quote_coverage

def literal(modes,lo,hi,t):
    knots={F(lo),F(hi)}
    for (a,b),(c,d) in product(modes,repeat=2):
        if b!=d:
            p=(t-a+c)/F(b-d)
            if lo<=p<=hi:knots.add(p)
    cuts=sorted(knots)
    rates=knots|{(a+b)/2 for a,b in zip(cuts,cuts[1:])}
    def acceptable(m,r):
        a,b=m
        return a+b*r<=min(x+y*r for x,y in modes)+t
    signatures={r:{m for m in modes if acceptable(m,r)} for r in rates}
    support=next(k for k in range(1,len(modes)+1)
                 if any(all(set(group)&v for v in signatures.values()) for group in combinations(modes,k)))
    return support,signatures,acceptable

class Exact(unittest.TestCase):
    def test_quoted_contrasts(self):
        a=quote_coverage(fixture(),1,2,0)
        self.assertEqual(a['confidence'],F(1,2))
        self.assertEqual(quote_coverage(fixture(),1,2,1)['confidence'],1)
        b=quote_coverage(((0,4),(1,1),(4,0)),0,4,F(1,4))
        self.assertEqual(b['confidence'],F(1,3))
        self.assertEqual(quote_coverage(((0,4),(1,1),(4,0)),0,4,4)['confidence'],1)

    def test_literal_full_rate_cover_and_upper_certificate(self):
        cases=(fixture(),((0,4),(1,1),(4,0)),((2,4),(3,3),(4,1),(7,0)),((1,0),))
        bands=((0,4),(1,2),(F(1,10),F(7,3)),(2,2))
        ts=(F(0),F(1,4),F(1),F(4))
        for modes,(lo,hi),t in product(cases,bands,ts):
            result=quote_coverage(modes,lo,hi,t)
            k,sig,ok=literal(modes,lo,hi,t)
            self.assertEqual(result['confidence'],F(1,k))
            self.assertEqual(sum(w for m,w in result['distribution']),1)
            for r,accept in sig.items():
                self.assertGreaterEqual(sum(w for m,w in result['distribution'] if m in accept),F(1,k))
            witnesses=result['witness_rates']
            self.assertEqual(len(witnesses),k)
            for m in modes:self.assertLessEqual(sum(ok(m,r) for r in witnesses),1)
