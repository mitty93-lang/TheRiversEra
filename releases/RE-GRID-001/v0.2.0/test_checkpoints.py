from fractions import Fraction as F
from itertools import product
import unittest
from checkpoints import solve
class Tests(unittest.TestCase):
 def test_joint_bounds(self):
    cases=paths=0
    for cap,res,rate,eff in product((3,5),(0,1),(1,3),(1,.5)):
        b={"capacity":cap,"reserve":res,"initial":res,"charge_kw":rate,"discharge_kw":rate,"charge_eff":eff,"discharge_eff":eff};e=F(str(eff))
        rows=[{"interval":str(i),"hours":1,"demand_min_kwh":d,"demand_max_kwh":d+1,"generation_min_kwh":g,"generation_max_kwh":g+1} for i,(d,g) in enumerate(((0,2),(2,0),(0,1),(1,0)))]
        w={"battery":b,"intervals":rows}
        constraints=[{"after":"1","max_cumulative_unserved_kwh":2,"min_stored_kwh":1},{"after":"3","max_cumulative_unserved_kwh":3,"min_stored_kwh":1.5}]
        z=solve({"worksheet":w,"checkpoints":constraints})
        for mode in ("every_range_trajectory","best_range_trajectory"):
            ans=z[mode];lim=ans["minimum_initial_kwh"];loc={F(res),F(cap)}
            if lim is not None:
                x=F(lim);loc.add(x)
                if x>res:loc.add((x+res)/2)
                if x<cap:loc.add((x+cap)/2)
            for v in ans["constraint_boundaries"]:
                if v["minimum_initial_kwh"] is not None:loc.add(F(v["minimum_initial_kwh"]))
            for start in loc:
                checks=[]
                for bits in product((0,1),repeat=8):
                    s=start;u=F(0);good=[]
                    for j,r in enumerate(rows):
                        gap=F(r["generation_min_kwh"]+bits[2*j+1])-F(r["demand_min_kwh"]+bits[2*j])
                        if gap>=0:s+=min(gap,rate,(cap-s)/e)*e
                        else:
                            served=min(-gap,rate,(s-res)*e);s-=served/e;u+=-gap-served
                        for c in constraints:
                            if c["after"]==str(j):good.extend((u<=F(str(c["max_cumulative_unserved_kwh"])),s>=F(str(c["min_stored_kwh"]))))
                    checks.append(all(good));paths+=1
                actual=all(checks) if mode=="every_range_trajectory" else any(checks)
                self.assertEqual(actual,lim is not None and start>=F(lim))
            cases+=1
    print("Independent joint deadline modes",cases,"forward endpoint paths",paths)
 def test_invalid(self):
    with self.assertRaises(ValueError):solve({})
if __name__=="__main__":unittest.main()
