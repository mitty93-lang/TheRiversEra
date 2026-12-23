"""Exact periodic fixed-state interval for a fictional HeatBuffer profile."""
import argparse,json
from pathlib import Path
from fractions import Fraction as F
from heatbuffer import read_text,no_duplicate_keys
from heat_retention import solve,rational
from heat_sequence import sequence
def periodic(d):
    if type(d)is not dict or set(d)!={"material","days"}:raise ValueError("material and repeating days required")
    q=sequence({**d,"initial_wh":0});cap=F(q["capacity_wh"])
    lo=F(0);hi=cap;a=F(1);b=F(0)
    def clamp(x,l=F(0),h=cap):return min(h,max(l,x))
    for day in d["days"]:
        for s in day:
            dt=F(s["minutes"],60);w,r,c,z=map(rational,(s["net_w"],s["retention"],s["charge_limit_w"],s["delivery_limit_w"]))
            delta=min(w,c)*dt if w>=0 else -min(-w,z)*dt
            lo,hi=clamp(r*lo+delta),clamp(r*hi+delta)
            a,b=r*a,r*b+delta
    if a<1:x=y=clamp(b/(1-a),lo,hi)
    elif b>0:x=y=hi
    elif b<0:x=y=lo
    else:x,y=lo,hi
    def forward(start):
        v=start
        for day in d["days"]:
            v=F(solve({"material":d["material"],"initial_wh":v,"intervals":day})["final_wh"])
        return v
    if forward(F(0))!=lo or forward(cap)!=hi or forward(x)!=x or forward(y)!=y:raise ArithmeticError("cycle replay invariant")
    return {"schema":"heatbuffer.retention-cycle.v1","capacity_wh":str(cap),"days":len(d["days"]),"map":{"slope":str(a),"offset_wh":str(b),"output_min_wh":str(lo),"output_max_wh":str(hi)},
            "periodic_initial_wh":[str(x),str(y)],"classification":"unique" if x==y else "interval","scope":"fictional passive thermal accounting only"}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("worksheet",type=Path);a=p.parse_args()
    try:print(json.dumps(periodic(json.loads(read_text(a.worksheet),object_pairs_hook=no_duplicate_keys)),indent=2,sort_keys=True))
    except (OSError,ValueError,KeyError,TypeError,ArithmeticError,RecursionError) as e:p.exit(2,str(e)+"\n")
if __name__=="__main__":main()
