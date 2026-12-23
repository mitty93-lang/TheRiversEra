"""Exact initial thermal stock required for a finite fictional service schedule."""
import argparse,json
from fractions import Fraction as F
from pathlib import Path
from heatbuffer import read_text,no_duplicate_keys
from heat_retention import solve,rational
from heat_sequence import sequence
def reserve(d):
    if type(d)is not dict or set(d)!={"material","days","terminal_reserve_wh"}:raise ValueError("invalid worksheet")
    base=sequence({"material":d["material"],"days":d["days"],"initial_wh":0})
    cap=F(base["capacity_wh"]);target=rational(d["terminal_reserve_wh"])
    if target<0 or target>cap:raise ValueError("terminal reserve outside capacity")
    trace=[];need=target;failure=None
    for day,steps in reversed(list(enumerate(d["days"],1))):
        for n,s in reversed(list(enumerate(steps,1))):
            w,r,ch,dis=map(rational,(s["net_w"],s["retention"],s["charge_limit_w"],s["delivery_limit_w"]))
            dt=F(s["minutes"],60);end=need
            if w<0 and -w>dis:
                failure={"day":day,"interval":n,"reason":"delivery-rate-limit"};break
            delta=(min(w,ch) if w>=0 else w)*dt
            required=max(F(0),end-delta)
            if not r:
                if required:failure={"day":day,"interval":n,"reason":"zero-retention"};break
                need=F(0)
            else:need=required/r
            if need>cap:
                failure={"day":day,"interval":n,"reason":"stock-capacity"};break
            if max(abs(need.numerator).bit_length(),need.denominator.bit_length())>10000:raise ValueError("exact arithmetic workload exceeded")
            trace.append({"day":day,"interval":n,"minimum_start_wh":str(need),"minimum_end_wh":str(end)})
        if failure:break
    def replay(x):
        unmet=F(0);v=x
        for day in d["days"]:
            z=solve({"material":d["material"],"initial_wh":v,"intervals":day});v=F(z["final_wh"]);unmet+=F(z["unmet_wh"])
        return v,unmet
    if failure:
        v,u=replay(cap)
        if u==0 and v>=target:raise ArithmeticError("infeasible result contradicts full-stock replay")
        return {"schema":"heatbuffer.finite-reserve.v1","capacity_wh":str(cap),"status":"infeasible","minimum_initial_wh":None,"blocking_constraint":failure,"full_stock_final_wh":str(v),"full_stock_unmet_wh":str(u),"scope":"fictional passive thermal accounting only"}
    v,u=replay(need)
    if u or v<target:raise ArithmeticError("threshold replay failed")
    if need:
        x=need-min(need,F(1,1000));vv,uu=replay(x)
        if uu==0 and vv>=target:raise ArithmeticError("lower threshold control failed")
    return {"schema":"heatbuffer.finite-reserve.v1","capacity_wh":str(cap),"status":"feasible","minimum_initial_wh":str(need),"terminal_reserve_wh":str(target),"threshold_final_wh":str(v),"threshold_unmet_wh":str(u),"required_stocks":trace[::-1],"scope":"fictional passive thermal accounting only"}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("worksheet",type=Path);a=p.parse_args()
    try:print(json.dumps(reserve(json.loads(read_text(a.worksheet),object_pairs_hook=no_duplicate_keys)),indent=2,sort_keys=True))
    except (OSError,ValueError,KeyError,TypeError,ArithmeticError,RecursionError) as e:p.exit(2,str(e)+"\n")
if __name__=="__main__":main()
