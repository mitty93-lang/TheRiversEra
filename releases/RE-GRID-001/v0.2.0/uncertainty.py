"""Bound modeled household unserved energy and storage for interval meter ranges."""
import argparse,json,math
from pathlib import Path
from homegrid import Battery,Interval,simulate,bounded

def solve(doc):
    if type(doc)is not dict or set(doc)!={"battery","intervals"}:raise ValueError("battery and intervals required")
    keys={"capacity","reserve","initial","charge_kw","discharge_kw","charge_eff","discharge_eff"}
    if type(doc["battery"])is not dict or set(doc["battery"])!=keys:raise ValueError("invalid battery fields")
    model=Battery(**doc["battery"]);model.validate();source=doc["intervals"]
    if type(source)is not list or not 1<=len(source)<=10000:raise ValueError("one to 10000 intervals required")
    def make(high):
        out=[]
        for r in source:
            if type(r)is not dict or set(r)!={"interval","hours","demand_min_kwh","demand_max_kwh","generation_min_kwh","generation_max_kwh"}:raise ValueError("invalid interval range")
            dl,dh,gl,gh=(bounded(k,r[k],0,1e7) for k in ("demand_min_kwh","demand_max_kwh","generation_min_kwh","generation_max_kwh"))
            if dl>dh or gl>gh:raise ValueError("reversed input range")
            out.append(Interval(r["interval"],r["hours"],dh if high else dl,gl if high else gh))
        return out
    worst=simulate(make(True),model);best=simulate(make(False),model)
    rows=[]
    for a,b in zip(best["intervals"],worst["intervals"]):
        if a["unmet_kwh"]>b["unmet_kwh"]+1e-8 or b["stored_end_kwh"]>a["stored_end_kwh"]+1e-8:raise ArithmeticError("monotonicity mismatch")
        rows.append({"interval":a["interval"],"unmet_min_kwh":a["unmet_kwh"],"unmet_max_kwh":b["unmet_kwh"],"stored_min_kwh":b["stored_end_kwh"],"stored_max_kwh":a["stored_end_kwh"]})
    return {"schema":"homegrid.interval-envelope.v1","total_unmet_min_kwh":best["totals"]["unmet_kwh"],"total_unmet_max_kwh":worst["totals"]["unmet_kwh"],"final_storage_min_kwh":worst["totals"]["final_stored_kwh"],"final_storage_max_kwh":best["totals"]["final_stored_kwh"],"intervals":rows,"scope":"ideal passive household energy accounting; independent rectangular interval ranges"}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("worksheet",type=Path);a=p.parse_args()
    try:
        with a.worksheet.open("rb") as f:b=f.read(2000001)
        if len(b)>2000000:raise ValueError("oversize")
        print(json.dumps(solve(json.loads(b)),indent=2,sort_keys=True,allow_nan=False))
    except (ValueError,TypeError,KeyError,ArithmeticError,RecursionError,OSError) as e:p.exit(2,str(e)+"\n")
if __name__=="__main__":main()
