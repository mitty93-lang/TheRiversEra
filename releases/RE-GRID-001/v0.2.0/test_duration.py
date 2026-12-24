import unittest
from fractions import Fraction as F
from itertools import product
from duration import solve
class Tests(unittest.TestCase):
 def test_endpoint_duration(self):
    cases=paths=0
    for cap,res,rate,eff in product((3,5),(0,1),(1,3),(1,.5)):
      b={"capacity":cap,"reserve":res,"initial":res,"charge_kw":rate,"discharge_kw":rate,"charge_eff":eff,"discharge_eff":eff};e=F(str(eff))
      rows=[{"interval":str(i),"hours":h,"demand_min_kwh":d,"demand_max_kwh":d+1,"generation_min_kwh":g,"generation_max_kwh":g+1} for i,(d,g,h) in enumerate(((0,2,1),(2,0,2),(0,1,1),(1,0,3)))]
      w={"battery":b,"intervals":rows}
      for thresh,nmax,hmax in ((0,1,2),(.5,2,2)):
       ans=solve({"worksheet":w,"interval_shortfall_threshold_kwh":thresh,"maximum_shortfall_intervals":nmax,"maximum_shortfall_hours":hmax})
       for mode in ("best_range_trajectory","every_range_trajectory"):
        r=ans[mode];bnd=r["minimum_initial_kwh"];pts=[F(x["initial_kwh"]) for x in r["step_curve"]]
        loc=set(pts)|{(x+y)/2 for x,y in zip(pts,pts[1:])}
        for start in loc:
          outcomes=[]
          for bits in product((0,1),repeat=8):
            s=start;u=0;hours=F(0)
            for j,row in enumerate(rows):
              gap=F(row["generation_min_kwh"]+bits[2*j+1])-F(row["demand_min_kwh"]+bits[2*j]);h=F(row["hours"])
              if gap>=0:s+=min(gap,rate*h,(cap-s)/e)*e
              else:
                served=min(-gap,rate*h,(s-res)*e);s-=served/e
                if -gap-served>F(str(thresh)):u+=1;hours+=h
            outcomes.append((u,hours));paths+=1
          q=(min(x[0] for x in outcomes),min(x[1] for x in outcomes)) if mode=="best_range_trajectory" else (max(x[0] for x in outcomes),max(x[1] for x in outcomes))
          rec=max((x for x in r["step_curve"] if F(x["initial_kwh"])<=start),key=lambda x:F(x["initial_kwh"]))
          self.assertEqual(q,(rec["shortfall_intervals"],F(rec["shortfall_hours"])))
          self.assertEqual(q[0]<=nmax and q[1]<=hmax,bnd is not None and start>=F(bnd))
        cases+=1
    print("Independent interval duration modes",cases,"forward endpoint paths",paths)
 def test_invalid(self):
    with self.assertRaises(ValueError):solve({})
if __name__=="__main__":unittest.main()
