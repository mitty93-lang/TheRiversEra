"""Compare two-date delivery allocations in the fictional HabitatWater accounting model."""
import argparse,json
from pathlib import Path
from dataclasses import replace
from decimal import Decimal as D, InvalidOperation
from habitat_water import Config, simulate

def solve(d):
    fields={"config","outage_length","outage_starts","delivery_days","maximum_total_units","unit_L","minimum_stock_L","max_unserved_L"}
    if type(d) is not dict or set(d)!=fields: raise ValueError("unexpected worksheet fields")
    c=d["config"]
    if type(c) is not dict or not set(c)<=set(Config.__dataclass_fields__)-{"outages","deliveries"}: raise ValueError("invalid config")
    base=Config(**{k:v if k in ("days","crew") else D(str(v)) for k,v in c.items()});base.validate()
    h=base.days;l=d["outage_length"];s=d["outage_starts"];t=d["delivery_days"];cap=d["maximum_total_units"]
    if type(l) is not int or not 1<=l<=h<=365 or type(cap) is not int or not 0<=cap<=200: raise ValueError("invalid horizon or cap")
    if type(s) is not list or not s or any(type(i) is not int or not 1<=i<=h-l+1 for i in s) or len(set(s))!=len(s): raise ValueError("invalid outage starts")
    if type(t) is not list or len(t)!=2 or any(type(i) is not int or not 1<=i<=h for i in t) or t[0]>=t[1]: raise ValueError("two increasing delivery dates required")
    step,stock,budget=[D(str(d[k])) for k in ("unit_L","minimum_stock_L","max_unserved_L")]
    if any(not i.is_finite() for i in (step,stock,budget)) or not 0<step<=D(10**9) or not 0<=stock<=D(10**9) or not 0<=budget<=D(10**9) or step*cap>D(10**9): raise ValueError("invalid volume criteria")
    if h*len(s)*(cap+1)*(cap+2)//2>2_000_000: raise ValueError("workload limit")
    counts=[];solutions=[];checks=0
    for total in range(cap+1):
        winners=[]
        for a in range(total+1):
            b=total-a
            rows=[]
            for start in sorted(s):
                r=simulate(replace(base,outages=((start,start+l-1),),deliveries=((t[0],a*step),(t[1],b*step))))["summary"];checks+=1
                rows.append({"outage_start":start,"minimum_stock_L":r["min_potable_L"],"unserved_L":r["unserved_L"],"total_losses_L":r["total_losses_L"]})
            if all(row["minimum_stock_L"]>=stock and row["unserved_L"]<=budget for row in rows):
                winners.append({"early_units":a,"late_units":b,"worst_losses_L":max(r["total_losses_L"] for r in rows),"scenarios":rows})
        counts.append({"total_units":total,"feasible_allocations":len(winners)})
        if winners:
            solutions=winners;break
    best=min(solutions,key=lambda r:(r["worst_losses_L"],r["early_units"])) if solutions else None
    return {"schema":"habitatwater.split-delivery.v1","minimum_total_units":None if not solutions else counts[-1]["total_units"],"feasible_minimum_allocations":solutions,"least_worst_loss_allocation":best,"checked_totals":counts,"scenario_paths":checks,"scope":"fictional numerical accounting, no physical qualification"}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("input",type=Path);args=p.parse_args()
    try:
        with args.input.open("rb") as f: raw=f.read(100001)
        if len(raw)>100000: raise ValueError("oversize input")
        print(json.dumps(solve(json.loads(raw)),indent=2,sort_keys=True,default=lambda v:format(v,"f")))
    except (OSError,ValueError,TypeError,InvalidOperation,ArithmeticError,RecursionError) as e: p.exit(2,str(e)+"\n")
if __name__=="__main__":main()
