"""Private periodic generation ramp sensitivity on an EclipseBuffer fixture."""
import argparse,json,sys
from fractions import Fraction as F
from pathlib import Path

def q(x):
    if isinstance(x,bool) or len(str(x))>30:
        raise ValueError("invalid numeric field")
    y=F(str(x))
    if y<0 or y>10**12:
        raise ValueError("numeric field outside supported range")
    return y

def solve(f,t,override=None):
    [[s,g],[e,zero]]=[list(map(q,x)) for x in f["segments"]]
    c=q(f["charge_w"]) if override is None else override
    d,B=q(f["discharge_w"]),q(f["capacity_j"])-q(f["reserve_j"])
    ec,ed=q(f["eta_charge"]),q(f["eta_discharge"])
    if not s or not e or not g or zero or t*2>s or not 0<ec<=1 or not 0<ed<=1 or B<0:
        raise ValueError("expected valid sunlight/eclipse, ramp, capacity, reserve and efficiencies")
    def margins(load):
        if load>g: return None
        peak=g-load
        cap=min(c,peak)
        supply=((s-2*t)*cap+2*t/g*(cap*peak-cap*cap/2))*ec
        need=(e*load+t*load*load/g)/ed
        feasible=load<=d and need<=B and supply>=need
        return feasible,need,supply-need
    low,high=0,int(min(d,g)*1000)+1
    while low+1<high:
        m=(low+high)//2
        r=margins(F(m,1000))
        if r and r[0]:low=m
        else:high=m
    _,need,balance=margins(F(low,1000))
    return {"sustained_mw":low,"next_infeasible_mw":high,"usable_storage_j":str(B),"capacity_needed_j":str(need),"cycle_balance_j":str(balance),"scope":"periodic two-phase analytic model with two linear ramps"}

def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("fixture",type=Path)
    a.add_argument("--ramp",default="0")
    a.add_argument("--charge-w")
    x=a.parse_args()
    try:
        with x.fixture.open("rb") as f:
            b=f.read(131073)
        if len(b)>131072:raise ValueError("fixture too large")
        print(json.dumps(solve(json.loads(b),q(x.ramp),q(x.charge_w) if x.charge_w is not None else None)))
    except (OSError,ValueError,KeyError,TypeError,ZeroDivisionError) as e:
        a.exit(2,f"held: {e}\n")

if __name__=="__main__":main()
