import itertools,json,unittest
from pathlib import Path
from orbittariff import solve
def p(n,s,b,v):return dict(need=n,solar=s,purchase_limit=b,unit_price=v)
def oracle(phases,c):
    # Enumerate simultaneous energy choices first, then all admissible cyclic battery offsets.
    best=None
    for bins in itertools.product(*(list(itertools.product(range(q['purchase_limit']+1),range(q['solar']+1))) for q in phases)):
        prefix=[0];cost=energy=0
        for q,(buy,sun) in zip(phases,bins):
            prefix.append(prefix[-1]+buy+sun-q['need'])
            cost+=buy*q['unit_price'];energy+=buy
        if prefix[-1] or max(prefix)-min(prefix)>c:continue
        x=cost,energy
        if best is None or x<best:best=x
    return best
class Tariff(unittest.TestCase):
    def test_all_tiny(self):
        ps=[p(*x) for x in itertools.product(range(2),repeat=4)]
        checks=0
        for pp in itertools.product(ps,repeat=3):
            for c in range(3):
                r=solve(list(pp),c)
                self.assertEqual(None if r['status']=='infeasible' else (r['cost'],r['purchased']),oracle(pp,c))
                if r['status']=='minimum':
                    a=r['phases']
                    for i,(q,w) in enumerate(zip(pp,a)):
                        self.assertEqual(w['end'],a[(i+1)%len(a)]['start'])
                        self.assertEqual(w['end'],w['start']+w['buy']+w['solar_used']-q['need'])
                        self.assertTrue(0<=w['buy']<=q['purchase_limit'] and 0<=w['solar_used']<=q['solar'])
                    self.assertLessEqual(max(w['end'] for w in a),c)
                checks+=1
        self.assertEqual(checks,12288)
    def test_example(self):
        d=json.loads(Path('EXAMPLE.json').read_text())
        self.assertEqual([solve(d['phases'],i).get('cost') for i in range(5)],[None,27,20,13,6])
    def test_reject(self):
        with self.assertRaises(ValueError):solve([p(1,0,1,-1)],0)
        with self.assertRaises(ValueError):solve([p(1,0,1,1)],True)
if __name__=='__main__':unittest.main()
