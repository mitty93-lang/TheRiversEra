"""Bounded exact startup trajectory toward stable repeating HeatBuffer operation."""
import argparse,json
from pathlib import Path
from fractions import Fraction as F
from heatbuffer import read_text,no_duplicate_keys
from heat_retention import solve,rational
from heat_cycle import periodic
def startup(d):
    if type(d)is not dict or set(d)!={"material","days","initial_wh","tolerance_wh","max_cycles"}:raise ValueError("invalid worksheet")
    model=periodic({"material":d["material"],"days":d["days"]});cap=F(model["capacity_wh"]);l,h=map(F,model["periodic_initial_wh"])
    x=rational(d["initial_wh"]);tol=rational(d["tolerance_wh"]);n=d["max_cycles"]
    if not 0<=x<=cap or not 0<=tol<=cap or type(n)is not int or not 0<=n<=120:raise ValueError("invalid startup assumptions")
    a,b,lo,hi=(F(model["map"][k]) for k in ("slope","offset_wh","output_min_wh","output_max_wh"))
    def bounded(v):
        if max(abs(v.numerator).bit_length(),v.denominator.bit_length())>10000:raise ValueError("exact arithmetic workload limit")
        return str(v)
    def advance(v):return min(hi,max(lo,a*v+b))
    trace=[];first=None
    for k in range(n+1):
        gap=max(F(0),l-x,x-h);trace.append({"cycle":k,"stock_wh":bounded(x),"distance_to_periodic_set_wh":bounded(gap)})
        if gap<=tol and first is None:first=k
        if k<n:
            y=advance(x)
            if max(F(0),l-y,y-h)>gap:raise ArithmeticError("distance invariant")
            x=y
    # Exact full daily recurrence at each periodic endpoint, rather than using
    # the affine summary alone for accepted/lost/delivered amounts.
    def steady(v):
        start=v;tot={k:F(0) for k in ("accepted_wh","delivered_wh","retention_loss_wh","spilled_wh","unmet_wh")}
        for day in d["days"]:
            r=solve({"material":d["material"],"initial_wh":v,"intervals":day})
            v=F(r["final_wh"])
            for k in tot:tot[k]+=F(r[k])
        if v!=start or tot["accepted_wh"]!=tot["delivered_wh"]+tot["retention_loss_wh"]:raise ArithmeticError("steady balance invariant")
        return {"initial_wh":bounded(start),**{k:bounded(v) for k,v in tot.items()}}
    return {"schema":"heatbuffer.retention-startup.v1","periodic":model,"first_cycle_within_tolerance":first,"tested_cycles":n,"trace":trace,"steady_balances":[steady(v) for v in sorted(set((l,h)))],"scope":"fictional passive thermal accounting only"}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("worksheet",type=Path);a=p.parse_args()
    try:print(json.dumps(startup(json.loads(read_text(a.worksheet),object_pairs_hook=no_duplicate_keys)),indent=2,sort_keys=True))
    except (OSError,ValueError,KeyError,TypeError,ArithmeticError,RecursionError) as e:p.exit(2,str(e)+"\n")
if __name__=="__main__":main()
