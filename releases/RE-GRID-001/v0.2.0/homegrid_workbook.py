"""HomeGrid RE-GRID-001 integrated fictional energy accounting casebook."""
import argparse, hashlib, json
from pathlib import Path
from fractions import Fraction as F
import uncertainty,reserve_boundary,shortfall,checkpoints,capacity_grid,duration,curtailment,deadline_joint,scenario_capacity
CREDIT="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC"
def nodup(pairs):
    d={}
    for k,v in pairs:
        if k in d:raise ValueError("duplicate JSON key")
        d[k]=v
    return d
def solve(doc):
    if type(doc)is not dict or set(doc)!={"battery","capacities_kwh","scenarios"}:raise ValueError("battery, capacities_kwh, scenarios required")
    sc=doc["scenarios"]
    if type(sc)is not list or not 1<=len(sc)<=8:raise ValueError("one to eight casebook scenarios")
    samples=[];all_cases=[]
    for x in sc:
        keys={"name","intervals","checkpoints","unserved_budget_kwh","curtailed_budget_kwh","interval_shortfall_threshold_kwh","maximum_shortfall_intervals","maximum_shortfall_hours"}
        if type(x)is not dict or set(x)!=keys:raise ValueError("invalid scenario fields")
        if type(x["intervals"])is not list or not 1<=len(x["intervals"])<=128 or type(x["checkpoints"])is not list:raise ValueError("bounded intervals/checkpoints required")
        samples.append({k:x[k] for k in ("name","intervals","checkpoints")})
    shared=scenario_capacity.solve({"battery":doc["battery"],"capacities_kwh":doc["capacities_kwh"],"scenarios":samples})
    for x in sc:
        w={"battery":doc["battery"],"intervals":x["intervals"]}
        lower_cp=[{k:c[k] for k in ("after","max_cumulative_unserved_kwh","min_stored_kwh")} for c in x["checkpoints"]]
        reports={
            "range":uncertainty.solve(w),"zero_unserved":reserve_boundary.solve(w),
            "shortfall":shortfall.solve({"worksheet":w,"unserved_budget_kwh":x["unserved_budget_kwh"]}),
            "deadline_lower":checkpoints.solve({"worksheet":w,"checkpoints":lower_cp}),
            "duration":duration.solve({"worksheet":w,**{k:x[k] for k in ("interval_shortfall_threshold_kwh","maximum_shortfall_intervals","maximum_shortfall_hours")}}),
            "curtailment":curtailment.solve({"worksheet":w,"unserved_budget_kwh":x["unserved_budget_kwh"],"curtailed_budget_kwh":x["curtailed_budget_kwh"]}),
            "deadline_joint":deadline_joint.solve({"worksheet":w,"checkpoints":x["checkpoints"]}),
            "capacity_grid":capacity_grid.solve({"worksheet":w,"checkpoints":x["checkpoints"],"capacities_kwh":doc["capacities_kwh"]}),
        }
        intervals={str(F(str(row["capacity_kwh"]))):row["robust_initial_interval"] for row in reports["capacity_grid"]["alternatives"]}
        for row in shared["alternatives"]:
            matches=[v["interval"] for v in row["scenario_intervals"] if v["name"]==x["name"]]
            if matches!=[intervals[str(F(str(row["capacity_kwh"])))]]:raise ArithmeticError("scenario grid consistency failure")
        all_cases.append({"name":x["name"],"analysis":reports})
    return {"schema":"homegrid.casebook.v2","credit":CREDIT,"scope":"fictional passive household energy accounting, not physical equipment selection or installation","scenarios":all_cases,"shared_capacity":shared}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("worksheet",type=Path);p.add_argument("--summary",action="store_true");args=p.parse_args()
    try:
        with args.worksheet.open("rb") as f:b=f.read(2_000_001)
        if len(b)>2_000_000:raise ValueError("input size limit")
        r=solve(json.loads(b,object_pairs_hook=nodup));r["input_sha256"]=hashlib.sha256(b).hexdigest()
        if args.summary:r={"schema":r["schema"],"credit":CREDIT,"scope":r["scope"],"input_sha256":r["input_sha256"],"scenario_summaries":[{"name":x["name"],"unmet_range_kwh":[x["analysis"]["range"]["total_unmet_min_kwh"],x["analysis"]["range"]["total_unmet_max_kwh"]],"joint_status":x["analysis"]["deadline_joint"]["status"],"joint_initial_interval":x["analysis"]["deadline_joint"]["robust_initial_interval"]} for x in r["scenarios"]],"shared_capacity":r["shared_capacity"]}
        print(json.dumps(r,sort_keys=True,indent=2,allow_nan=False));return 0
    except (ValueError,TypeError,KeyError,OSError,ArithmeticError,RecursionError) as e:p.exit(2,str(e)+"\n")
if __name__=="__main__":raise SystemExit(main())
