"""Bounded allocation with zero or one omitted fictional delivery in every scenario."""
import argparse,json,math
from pathlib import Path
from dataclasses import replace
from decimal import Decimal as D,InvalidOperation
from habitat_water import Config,simulate
def distributions(total,caps):
    if len(caps)==1:
        if total<=caps[0]:yield (total,)
        return
    for v in range(max(0,total-sum(caps[1:])),min(total,caps[0])+1):
        for tail in distributions(total-v,caps[1:]):yield (v,*tail)
def solve(d):
    if type(d)is not dict or set(d)!={"config","scenarios","delivery_days","date_caps_units","maximum_total_units","unit_L","minimum_stock_L","max_unserved_L"}:raise ValueError("invalid worksheet")
    c=d["config"]
    if type(c)is not dict or not set(c)<=set(Config.__dataclass_fields__)-{"outages","deliveries"}:raise ValueError("invalid config")
    b=Config(**{k:v if k in ("days","crew") else D(str(v)) for k,v in c.items()});b.validate();h=b.days
    t,cs,n=d["delivery_days"],d["date_caps_units"],d["maximum_total_units"]
    if type(t)is not list or not 2<=len(t)<=4 or any(type(x)is not int or not 1<=x<=h for x in t) or t!=sorted(set(t)):raise ValueError("two to four increasing delivery dates required")
    if type(cs)is not list or len(cs)!=len(t) or any(type(x)is not int or not 0<=x<=100 for x in cs) or type(n)is not int or not 0<=n<=100 or h>365:raise ValueError("invalid allocation bounds")
    ss=d["scenarios"]
    if type(ss)is not list or not 1<=len(ss)<=20:raise ValueError("bounded scenario list")
    scenarios=[]
    for s in ss:
        if type(s)is not dict or set(s)!={"name","outages"} or type(s["name"])is not str or not 1<=len(s["name"])<=64 or any(s["name"]==q[0] for q in scenarios):raise ValueError("invalid scenario")
        o=s["outages"]
        if type(o)is not list or len(o)>10 or any(type(x)is not list or len(x)!=2 or any(type(y)is not int for y in x) or not 1<=x[0]<=x[1]<=h for x in o):raise ValueError("invalid outage intervals")
        scenarios.append((s["name"],tuple(map(tuple,o))))
    step,stock,budget=(D(str(d[k])) for k in ("unit_L","minimum_stock_L","max_unserved_L"))
    if any(not x.is_finite() for x in (step,stock,budget)) or not 0<step<=D("1e9") or not 0<=stock<=D("1e9") or not 0<=budget<=D("1e9") or n*step>D("1e9"):raise ValueError("invalid volume bounds")
    if h*len(ss)*(1+len(t))*min(math.comb(n+len(t),len(t)),math.prod(x+1 for x in cs))>2_000_000:raise ValueError("workload limit")
    checked=0;winners=[];count=[]
    for total in range(n+1):
        for x in distributions(total,cs):
            rows=[]
            for label,o in scenarios:
                for omitted in (None,*t):
                    z=simulate(replace(b,outages=o,deliveries=tuple((day,units*step) for day,units in zip(t,x) if day!=omitted)))["summary"];checked+=1
                    rows.append({"name":label,"omitted_day":omitted,"minimum_stock_L":z["min_potable_L"],"unserved_L":z["unserved_L"],"losses_L":z["total_losses_L"],"delivered_L":z["deliveries_L"]})
            if all(z["minimum_stock_L"]>=stock and z["unserved_L"]<=budget for z in rows):
                winners.append({"units":list(x),"worst_losses_L":max(z["losses_L"] for z in rows),"scenarios":rows})
        count.append({"total_units":total,"feasible":len(winners)})
        if winners:break
    return {"schema":"habitatwater.omission.v1","delivery_days":t,"minimum_total_units":count[-1]["total_units"] if winners else None,"minimum_allocations":winners,"least_worst_loss":min(winners,key=lambda x:(x["worst_losses_L"],x["units"])) if winners else None,"checked_totals":count,"scenario_paths":checked,"scope":"fictional numerical accounting only, no physical reserve or water safety claim"}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("worksheet",type=Path);a=p.parse_args()
    try:
        with a.worksheet.open("rb") as f:b=f.read(100001)
        if len(b)>100000:raise ValueError("oversize")
        print(json.dumps(solve(json.loads(b)),sort_keys=True,indent=2,default=lambda x:format(x,"f")))
    except (OSError,ValueError,KeyError,TypeError,InvalidOperation,ArithmeticError,RecursionError) as e:p.exit(2,str(e)+"\n")
if __name__=="__main__":main()
