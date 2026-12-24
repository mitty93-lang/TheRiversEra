from fractions import Fraction as F
from itertools import product
import unittest
from shortfall import solve
class Tests(unittest.TestCase):
 def test_independent_forward(self):
    cases=traj=0
    for cap,res,rate,eff in product((3,5),(0,1),(1,3),(1,.5)):
        b={"capacity":cap,"reserve":res,"initial":res,"charge_kw":rate,"discharge_kw":rate,"charge_eff":eff,"discharge_eff":eff};e=F(str(eff))
        rows=[{"interval":str(i),"hours":1,"demand_min_kwh":d,"demand_max_kwh":d+1,"generation_min_kwh":g,"generation_max_kwh":g+1} for i,(d,g) in enumerate(((0,2),(2,0),(0,1),(1,0)))]
        w={"battery":b,"intervals":rows};r=solve({"worksheet":w,"unserved_budget_kwh":1.5})
        for mode in ("every_range_trajectory","best_range_trajectory"):
            z=r[mode];pts=[tuple(F(a[k]) for k in ("initial_kwh","final_kwh","unserved_kwh")) for a in z["breakpoints"]]
            locations={p[0] for p in pts}
            locations.update((a[0]+b[0])/2 for a,b in zip(pts,pts[1:]))
            if z["minimum_initial_kwh"] is not None:locations.add(F(z["minimum_initial_kwh"]))
            if z["minimum_initial_kwh"] is None:self.assertGreater(pts[-1][2],F(3,2))
            for start in locations:
                outcomes=[]
                for bits in product((0,1),repeat=8):
                    s=start;u=F(0)
                    for j,row in enumerate(rows):
                        gap=F(row["generation_min_kwh"]+bits[2*j+1])-F(row["demand_min_kwh"]+bits[2*j])
                        if gap>=0:s+=min(gap,rate,(cap-s)/e)*e
                        else:
                            served=min(-gap,rate,(s-res)*e);s-=served/e;u+=-gap-served
                    outcomes.append((u,s));traj+=1
                expected=(max(q[0] for q in outcomes),min(q[1] for q in outcomes)) if mode=="every_range_trajectory" else (min(q[0] for q in outcomes),max(q[1] for q in outcomes))
                if z["minimum_initial_kwh"] is not None:
                    boundary=F(z["minimum_initial_kwh"])
                    if start==boundary:self.assertLessEqual(expected[0],F(3,2))
                    elif start<boundary:self.assertGreater(expected[0],F(3,2))
                for a,b in zip(pts,pts[1:]):
                    if a[0]<=start<=b[0]:
                        t=(start-a[0])/(b[0]-a[0]);self.assertEqual(expected,(a[2]+t*(b[2]-a[2]),a[1]+t*(b[1]-a[1])));break
            cases+=1
    print("Independent curve modes",cases,"forward endpoint paths",traj)
 def test_invalid(self):
    with self.assertRaises(ValueError):solve({})
if __name__=="__main__":unittest.main()
