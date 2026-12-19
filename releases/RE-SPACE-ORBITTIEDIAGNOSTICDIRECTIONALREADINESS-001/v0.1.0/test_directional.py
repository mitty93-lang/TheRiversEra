import itertools,unittest
from directional import certify
class Exact(unittest.TestCase):
    def test_literal(self):
        for a,b,e,n in itertools.product(range(3),range(3),range(2),range(7)):
            for reports in itertools.product((0,1,None),repeat=n):
                if reports.count(None)>e: continue
                possible=lambda pre:{t for t in (0,1) if sum(x is not None and x!=t for x in pre)<=(a if t==0 else b)}
                if not possible(reports):continue
                expected=next(((i,next(iter(v))) for i in range(1,n+1) if len(v:=possible(reports[:i]))==1),None)
                self.assertEqual(certify(reports,a,b,e),expected)
    def test_bounds(self):
        for a,b,e in itertools.product(range(4),repeat=3):
            self.assertEqual(certify([1]*(a+1),a,b,e),(a+1,1))
            self.assertEqual(certify([0]*(b+1),a,b,e),(b+1,0))
            prefix=[None]*e+[0]*b+[1]*a
            self.assertIsNone(certify(prefix,a,b,e))
            self.assertEqual(certify(prefix+[1],a,b,e),(a+b+e+1,1))
