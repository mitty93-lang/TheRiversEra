"""Compare exact fictional joint resource scenario calendars; no live controls."""
import argparse,json,re
from fractions import Fraction as F
from decimal import Decimal as D
from dataclasses import replace
from itertools import product
from pathlib import Path
from waterenergy import solve,H

def calendar_table(c):
    native=solve(c) # original validates all input fields and provides reference optimum
    model=H["Config"](**{k:v if k in ("days","crew") else D(v) for k,v in c["water"].items()})
    n=model.days;base,extra,cap,initial,target,ec,ed=map(lambda k:F(c[k]),("base_kwh","recycler_kwh","capacity_kwh","initial_kwh","terminal_kwh","charging_efficiency","discharging_efficiency"))
    result={}
    for bits in product((0,1),repeat=n):
        days=tuple(i+1 for i,on in enumerate(bits) if on)
        e=initial;energy=[]
        for g,on in zip(map(F,c["generation_kwh"]),bits):
            net=g-base-extra*on;e=min(cap,e+(ec*net if net>=0 else net/ed));energy.append(e)
        power_ok=min(energy)>=0 and e>=target
        w=H["simulate"](replace(model,outages=tuple((i+1,i+1) for i,on in enumerate(bits) if not on)))
        summary=w["summary"];water_ok=summary["first_reserve_breach_day"] is None and summary["first_unserved_day"] is None
        result[days]={"water_ok":water_ok,"power_ok":power_ok,"minimum_water_L":str(summary["min_potable_L"]),"terminal_energy_kwh":str(e),"energy_per_day_kwh":list(map(str,energy)),"water_per_day_L":[str(r["potable_L"]) for r in w["daily"]]}
    return native,result

def workbook(d):
    if not isinstance(d,dict) or set(d)!={"scenarios"}:raise ValueError("expected scenarios")
    scenarios=d["scenarios"]
    if not isinstance(scenarios,list) or not 1<=len(scenarios)<=6:raise ValueError("1–6 fictional scenarios required")
    names=[];tables=[];reports=[];horizon=None
    for s in scenarios:
        if not isinstance(s,dict) or set(s)!={"name","model"} or not isinstance(s["name"],str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,39}",s["name"]) or s["name"] in names:raise ValueError("invalid or duplicate scenario name")
        name=s["name"];n=s["model"]["water"]["days"]
        if horizon is not None and n!=horizon:raise ValueError("all scenarios must share a finite horizon")
        horizon=n;native,t=calendar_table(s["model"]);names.append(name);tables.append(t)
        feasible=[k for k,r in t.items() if r["power_ok"] and r["water_ok"]]
        reports.append({"name":name,"native":native,"joint_feasible_calendars":len(feasible),"water_feasible_calendars":sum(r["water_ok"] for r in t.values()),"power_feasible_calendars":sum(r["power_ok"] for r in t.values())})
    common=[k for k in tables[0] if all(t[k]["power_ok"] and t[k]["water_ok"] for t in tables)]
    if common:
        # Same fixed calendar; tie-break by worst terminal energy, then dates.
        best=min(common,key=lambda k:(len(k),-min(F(t[k]["terminal_energy_kwh"]) for t in tables),k))
        chosen={"days":list(best),"scenario_trajectories":[{"name":name,**t[best]} for name,t in zip(names,tables)]}
    else:chosen=None
    return {"scenario_reports":reports,"common_feasible_calendars":len(common),"common_calendar":chosen}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("worksheet",type=Path);a=p.parse_args()
    try:
        with a.worksheet.open("rb") as f:raw=f.read(65537)
        if len(raw)>65536:raise ValueError("worksheet exceeds 64 KiB")
        print(json.dumps(workbook(json.loads(raw)),indent=2,sort_keys=True))
    except (ValueError,KeyError,TypeError,OSError,ArithmeticError,RecursionError) as e:p.exit(2,f"worksheet error: {e}\n")
if __name__=="__main__":main()
