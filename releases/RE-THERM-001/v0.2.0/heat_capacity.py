"""Exact continuous capacity lower bound for fictional finite thermal service schedules."""
import argparse,json
from fractions import Fraction as F
from pathlib import Path
from heatbuffer import read_text,no_duplicate_keys
from heat_retention import rational
from heat_sequence import sequence
def solve(d):
    if type(d)is not dict or set(d)!={"material","scenarios"}:raise ValueError("invalid worksheet")
    ss=d["scenarios"]
    if type(ss)is not list or not 1<=len(ss)<=16:raise ValueError("bounded scenario list required")
    names=[];per=[]
    for s in ss:
        if type(s)is not dict or set(s)!={"name","days","terminal_reserve_wh"} or type(s["name"])is not str or not 1<=len(s["name"])<=64:raise ValueError("invalid scenario")
        if s["name"] in names:raise ValueError("duplicate scenario")
        names.append(s["name"]);terminal=rational(s["terminal_reserve_wh"])
        if terminal<0:raise ValueError("negative reserve")
        v=sequence({"material":{**d["material"],"mass_kg":1},"days":s["days"],"initial_wh":0});density=F(v["capacity_wh"])
        if density<=0:raise ValueError("positive per-unit storage required")
        need=terminal;capacity=terminal;failure=None
        for day in reversed(s["days"]):
            for row in reversed(day):
                w,r,c,z=map(rational,(row["net_w"],row["retention"],row["charge_limit_w"],row["delivery_limit_w"]))
                dt=F(row["minutes"],60)
                if w<0 and -w>z:failure="delivery-rate-limit";break
                delta=(min(w,c) if w>=0 else w)*dt
                x=max(F(0),need-delta)
                if not r and x:failure="zero-retention";break
                need=x/r if r else F(0);capacity=max(capacity,need)
                if max(abs(need.numerator).bit_length(),need.denominator.bit_length())>10000:raise ValueError("exact arithmetic workload")
            if failure:break
        per.append({"name":s["name"],"status":"infeasible" if failure else "feasible","reason":failure,"minimum_capacity_wh":None if failure else str(capacity),"minimum_initial_wh":None if failure else str(need)})
    if any(x["status"]=="infeasible" for x in per):return {"schema":"heatbuffer.capacity-threshold.v1","status":"infeasible","scenarios":per,"scope":"fictional passive thermal accounting only"}
    cap=max(F(x["minimum_capacity_wh"]) for x in per);initial=max(F(x["minimum_initial_wh"]) for x in per)
    def replay(c,x,s):
        v=x;unmet=F(0)
        for day in s["days"]:
            for row in day:
                w,r,ch,dis=map(rational,(row["net_w"],row["retention"],row["charge_limit_w"],row["delivery_limit_w"]));dt=F(row["minutes"],60);v*=r
                if w>=0:v=min(c,v+min(w,ch)*dt)
                else:
                    delivered=min(-w*dt,dis*dt,v);v-=delivered;unmet+=-w*dt-delivered
        return unmet==0 and v>=rational(s["terminal_reserve_wh"])
    if initial>cap or not all(replay(cap,initial,s) for s in ss):raise ArithmeticError("threshold replay failed")
    if cap:
        smaller=cap-min(cap,F(1,1000))
        if all(replay(smaller,smaller,s) for s in ss):raise ArithmeticError("smaller capacity control failed")
    return {"schema":"heatbuffer.capacity-threshold.v1","status":"feasible","minimum_capacity_wh":str(cap),"minimum_mass_kg":str(cap/density),"common_initial_wh":str(initial),"specific_capacity_wh_per_kg":str(density),"scenarios":per,"scope":"fictional passive thermal accounting only; fixed supplied rates and retention"}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("worksheet",type=Path);a=p.parse_args()
    try:print(json.dumps(solve(json.loads(read_text(a.worksheet),object_pairs_hook=no_duplicate_keys)),indent=2,sort_keys=True))
    except (OSError,ValueError,TypeError,KeyError,ArithmeticError,RecursionError) as e:p.exit(2,str(e)+"\n")
if __name__=="__main__":main()
