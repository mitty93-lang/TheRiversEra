from fractions import Fraction as F
from itertools import product
import unittest
from reserve_boundary import solve
class Tests(unittest.TestCase):
 def test_finite_forward_search(self):
    count=trajectories=0
    for cap,res,rate,eff,night_load in product((3,5),(0,1),(1,3),(1,.5),(1,2)):
        b={"capacity":cap,"reserve":res,"initial":res,"charge_kw":rate,"discharge_kw":rate,"charge_eff":eff,"discharge_eff":eff}
        rows=[{"interval":str(i),"hours":1,"demand_min_kwh":d,"demand_max_kwh":d+1,"generation_min_kwh":g,"generation_max_kwh":g+1} for i,(d,g) in enumerate(((0,2),(night_load,0),(0,1)))]
        r=solve({"battery":b,"intervals":rows});e=F(str(eff));out=[]
        for start2 in range(2*res,2*cap+1):
            start=F(start2,2);flags=[]
            for bits in product((0,1),repeat=6):
                s=start;unserved=F(0)
                for i,row in enumerate(rows):
                    demand=F(row["demand_min_kwh"]+bits[2*i]);gen=F(row["generation_min_kwh"]+bits[2*i+1]);net=gen-demand
                    if net>=0:s+=min(net,rate,(cap-s)/e)*e
                    else:
                        served=min(-net,rate,(s-res)*e);s-=served/e;unserved+=-net-served
                flags.append(unserved==0);trajectories+=1
            out.append((start,all(flags),any(flags)))
        for name,i in (("every_range_trajectory",1),("best_range_trajectory",2)):
            ok=[v[0] for v in out if v[i]]
            if ok:self.assertEqual(F(r[name]["minimum_initial_kwh"]),min(ok))
            else:self.assertEqual(r[name]["status"],"infeasible")
        count+=1
    print("Independent forward cases",count,"endpoint trajectories",trajectories)
 def test_bad_input(self):
    with self.assertRaises(ValueError):solve({})
if __name__=="__main__":unittest.main()
