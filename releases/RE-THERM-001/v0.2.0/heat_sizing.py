"""Compare discrete fictional thermal-store mass candidates against service schedules."""
import argparse,json
from fractions import Fraction as F
from pathlib import Path
from heatbuffer import read_text,no_duplicate_keys
from heat_retention import solve,rational
from heat_sequence import sequence
from heat_reserve import reserve
def size(d):
    if type(d)is not dict or set(d)!={"material","mass_candidates_kg","scenarios"}:raise ValueError("invalid worksheet")
    masses=d["mass_candidates_kg"];scenarios=d["scenarios"]
    if type(masses)is not list or not 1<=len(masses)<=32 or type(scenarios)is not list or not 1<=len(scenarios)<=16:raise ValueError("bounded candidate and scenario lists required")
    if len(set(map(rational,masses)))!=len(masses) or any(rational(m)<=0 for m in masses):raise ValueError("unique positive masses required")
    ids=[]
    for s in scenarios:
        if type(s)is not dict or set(s)!={"name","days","terminal_reserve_wh"} or type(s["name"])is not str or not 1<=len(s["name"])<=64 or rational(s["terminal_reserve_wh"])<0:raise ValueError("invalid scenario")
        ids.append(s["name"])
    if len(set(ids))!=len(ids):raise ValueError("duplicate scenario")
    if sum(sum(map(len,s["days"])) for s in scenarios)*len(masses)>10000:raise ValueError("workload exceeded")
    results=[]
    for mass in sorted(masses,key=rational):
        m={**d["material"],"mass_kg":mass};rows=[]
        for s in scenarios:
            cap=F(sequence({"material":m,"days":s["days"],"initial_wh":0})["capacity_wh"])
            if rational(s["terminal_reserve_wh"])>cap:
                rows.append({"name":s["name"],"status":"infeasible","reason":"terminal-reserve-capacity"});continue
            r=reserve({"material":m,"days":s["days"],"terminal_reserve_wh":s["terminal_reserve_wh"]})
            rows.append({"name":s["name"],"status":r["status"],"minimum_initial_wh":r["minimum_initial_wh"],"reason":r.get("blocking_constraint",{}).get("reason")})
        feasible=all(x["status"]=="feasible" for x in rows)
        common=max(F(x["minimum_initial_wh"]) for x in rows) if feasible else None
        if feasible:
            for s in scenarios:
                stock=common;unmet=F(0)
                for day in s["days"]:
                    r=solve({"material":m,"initial_wh":stock,"intervals":day});stock=F(r["final_wh"]);unmet+=F(r["unmet_wh"])
                if unmet or stock<rational(s["terminal_reserve_wh"]):raise ArithmeticError("common reserve replay failed")
        results.append({"mass_kg":str(rational(mass)),"capacity_wh":str(cap),"status":"feasible" if feasible else "infeasible","common_minimum_initial_wh":None if not feasible else str(common),"scenarios":rows})
    selected=next((x for x in results if x["status"]=="feasible"),None)
    return {"schema":"heatbuffer.discrete-scenario-sizing.v1","minimum_sampled_mass_kg":None if selected is None else selected["mass_kg"],"minimum_sampled_initial_wh":None if selected is None else selected["common_minimum_initial_wh"],"candidates":results,"scope":"fictional passive thermal accounting, sampled alternatives only"}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("worksheet",type=Path);a=p.parse_args()
    try:print(json.dumps(size(json.loads(read_text(a.worksheet),object_pairs_hook=no_duplicate_keys)),indent=2,sort_keys=True))
    except (OSError,ValueError,TypeError,KeyError,ArithmeticError,RecursionError) as e:p.exit(2,str(e)+"\n")
if __name__=="__main__":main()
