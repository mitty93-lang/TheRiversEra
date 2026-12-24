"""Exact initial stored-energy boundary for hypothetical household meter ranges."""
from fractions import Fraction as F
from pathlib import Path
import argparse,json
from uncertainty import solve as validate

def f(x):
    if type(x) not in (float,int):raise ValueError("numerical value required")
    return F(str(x))
def solve(doc):
    validate(doc)
    b={k:f(v) for k,v in doc["battery"].items()}
    C,R=b["capacity"],b["reserve"]
    def boundary(worst):
        required=R;records=[]
        for row in reversed(doc["intervals"]):
            net=f(row["generation_min_kwh" if worst else "generation_max_kwh"])-f(row["demand_max_kwh" if worst else "demand_min_kwh"])
            duration=f(row["hours"])
            if net<0:
                if -net>b["discharge_kw"]*duration:
                    return {"status":"infeasible","interval":row["interval"],"reason":"interval energy exceeds modeled discharge rate"}
                required+=(-net)/b["discharge_eff"]
            else:
                required=max(R,required-min(net,b["charge_kw"]*duration)*b["charge_eff"])
            if required>C:return {"status":"infeasible","interval":row["interval"],"reason":"required stored energy exceeds modeled capacity"}
            records.append({"interval":row["interval"],"minimum_start_kwh":str(required)})
        return {"status":"feasible","minimum_initial_kwh":str(required),"suffix_boundaries":list(reversed(records)),"scenario_initial_meets_boundary":b["initial"]>=required}
    return {"schema":"homegrid.reserve-boundary.v1","every_range_trajectory":boundary(True),"best_range_trajectory":boundary(False),"scope":"exact ideal interval energy accounting from assumed rectangular meter ranges; not physical equipment or dispatch"}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("worksheet",type=Path);a=p.parse_args()
    try:
        with a.worksheet.open("rb") as s:b=s.read(2000001)
        if len(b)>2000000:raise ValueError("oversize")
        print(json.dumps(solve(json.loads(b)),indent=2,sort_keys=True,allow_nan=False))
    except (ValueError,TypeError,KeyError,ArithmeticError,RecursionError,OSError) as e:p.exit(2,str(e)+"\n")
if __name__=="__main__":main()
