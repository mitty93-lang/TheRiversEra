import unittest,itertools
from fractions import Fraction as F
from test_heat_retention import MAT
from test_heat_sequence import s
from heat_cycle import periodic
class CycleTest(unittest.TestCase):
    def test_exact_independent_sampled_map(self):
        n=0
        for r,q,w,v,c,z in itertools.product([0,.5,1],[0,.5,1],[-20,0,20],[-20,0,20],[0,20],[0,10]):
            d={"material":MAT,"days":[[s(w,r,c,z),s(v,q,c,z)]]}
            o=periodic(d);m=o["map"];l,h=map(F,(m["output_min_wh"],m["output_max_wh"]));a,b=map(F,(m["slope"],m["offset_wh"]))
            def exact(x):
                for power,ret in [(w,r),(v,q)]:
                    x*=F(ret)
                    if power>=0:x+=min(540-x,12*power,12*c)
                    else:x-=min(x,-12*power,12*z)
                return x
            x,y=map(F,o["periodic_initial_wh"]);self.assertEqual(exact(x),x);self.assertEqual(exact(y),y)
            for i in range(0,541,20):
                u=F(i);actual=exact(u);self.assertEqual(actual,min(h,max(l,a*u+b)))
                if actual==u:self.assertTrue(x<=u<=y)
                n+=1
        print("Independent sampled start-state map cases:",n)
    def test_no_loss_neutral_interval(self):
        d={"material":MAT,"days":[[s(10,1,10,10),s(-10,1,10,10)]]}
        self.assertEqual(periodic(d)["periodic_initial_wh"],["0","420"])
    def test_contraction(self):
        d={"material":MAT,"days":[[s(10,.5,10,10),s(-5,.5,10,10)]]}
        self.assertEqual(periodic(d)["periodic_initial_wh"],["0","0"])
    def test_multiday_unique(self):
        d={"material":MAT,"days":[[s(10,.5),s(0,1)],[s(0,1),s(0,.5)]]}
        self.assertEqual(periodic(d)["periodic_initial_wh"],["80","80"])
