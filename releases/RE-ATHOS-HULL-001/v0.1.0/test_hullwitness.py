import random,unittest
from hullwitness import hull
class HullTest(unittest.TestCase):
    def test_known(self):
        self.assertEqual(hull([[0,0],[2,0],[2,2],[0,2],[1,1]])['area'],'4')
    def test_independent_supporting_lines(self):
        r=random.Random(201)
        for _ in range(150):
            a=sorted({(r.randrange(-5,6),r.randrange(-5,6)) for _ in range(12)})
            want=set()
            for p in a:
                for q in a:
                    if p==q:continue
                    dx,dy=q[0]-p[0],q[1]-p[1]
                    offsets=[(dx*(x[1]-p[1])-dy*(x[0]-p[0]), dx*(x[0]-p[0])+dy*(x[1]-p[1])) for x in a]
                    if min(d for d,_ in offsets)<0:continue
                    edge=[s for d,s in offsets if d==0]
                    if min(edge)==0 and max(edge)==dx*dx+dy*dy:want|={p,q}
            if len(a)==1:want=set(a)
            got=hull(list(map(list,a)))
            self.assertEqual(set(tuple(map(int,p)) for p in got['extreme_points']),want)
    def test_degenerate_and_bad(self):
        self.assertEqual(hull([[0,0],[1,1],[2,2]])['kind'],'line')
        self.assertEqual(hull([[1,1]])['area'],'0')
        with self.assertRaises(ValueError):hull([['1/0',1]])
