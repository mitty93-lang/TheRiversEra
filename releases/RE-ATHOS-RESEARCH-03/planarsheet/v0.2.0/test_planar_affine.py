import unittest,itertools
from planar_affine import solve
from planar_holes import solve as region
from test_planar_holes import rect
class Test(unittest.TestCase):
    def test_independent_transformed_vertices(self):
        count=0
        o=rect(0,0,10,8);h=[rect(1,1,2,2),rect(6,4,2,2)]
        for a,b,c,e in itertools.product(range(-2,3),repeat=4):
            if a*e==b*c:continue
            u,v=3,-5
            def conv(r):
                return [[str(a*int(x)+b*int(y)+u),str(c*int(x)+e*int(y)+v)] for x,y in r]
            d={"region":{"unit":"cm","outer":o,"holes":h},"matrix":[[str(a),str(b)],[str(c),str(e)]],"translation":[str(u),str(v)]}
            q=solve(d);r=region({"unit":"cm","outer":conv(o),"holes":[conv(x) for x in h]})
            for k in ("area_exact","centroid_exact","raw_x2_y2_xy","central_x2_y2_xy"):self.assertEqual(q[k],r[k])
            self.assertEqual(q["orientation_reversed"],a*e-b*c<0);count+=1
        print("Independent transformed polygon cases:",count)
    def test_singular(self):
        with self.assertRaises(ValueError):solve({"region":{},"matrix":[["1","2"],["2","4"]],"translation":["0","0"]})
