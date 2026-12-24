import itertools,unittest,json
from fractions import Fraction as F
from pathlib import Path
from uncertainty import solve
class Test(unittest.TestCase):
 def test_exhaustive_endpoints(self):
    count=0
    for capacity,reserve,initial,eff,rate in itertools.product((3,5),(0,1),(1,2),(F(1),F(1,2)),(1,3)):
        if initial<reserve or initial>capacity:continue
        b={"capacity":capacity,"reserve":reserve,"initial":initial,"charge_kw":rate,"discharge_kw":rate,"charge_eff":float(eff),"discharge_eff":float(eff)}
        src=[{"interval":str(i),"hours":1,"demand_min_kwh":d,"demand_max_kwh":d+1,"generation_min_kwh":g,"generation_max_kwh":g+1} for i,(d,g) in enumerate(((0,2),(3,0),(1,1),(2,0)))]
        result=solve({"battery":b,"intervals":src});hist=[]
        for bits in itertools.product((0,1),repeat=8):
            soc=F(initial);unmet=F(0);rows=[]
            for i,r in enumerate(src):
                d=F(r["demand_min_kwh"]+bits[2*i]);g=F(r["generation_min_kwh"]+bits[2*i+1]);net=g-d
                if net>=0:soc+=min(net,rate,(capacity-soc)/eff)*eff;miss=0
                else:
                    served=min(-net,rate,(soc-reserve)*eff);soc-=served/eff;miss=-net-served
                unmet+=miss;rows.append((soc,miss))
            hist.append((unmet,soc,rows))
        self.assertAlmostEqual(result["total_unmet_min_kwh"],float(min(h[0] for h in hist)));self.assertAlmostEqual(result["total_unmet_max_kwh"],float(max(h[0] for h in hist)))
        for i,row in enumerate(result["intervals"]):
            self.assertAlmostEqual(row["stored_min_kwh"],float(min(h[2][i][0] for h in hist)));self.assertAlmostEqual(row["stored_max_kwh"],float(max(h[2][i][0] for h in hist)))
            self.assertAlmostEqual(row["unmet_min_kwh"],float(min(h[2][i][1] for h in hist)));self.assertAlmostEqual(row["unmet_max_kwh"],float(max(h[2][i][1] for h in hist)))
        count+=1
    print("Independent rational scenario grids",count,"endpoint trajectories",count*256)
 def test_invalid(self):
    d=json.loads(Path("uncertainty-example.json").read_text());d["intervals"][0]["demand_max_kwh"]=-1
    with self.assertRaises(ValueError):solve(d)
