"""Certify optional window power without sacrificing mandatory orbital loads."""
from fractions import Fraction as F
import json
from pathlib import Path
import re
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from retainbuffer import q
from orbitbracket import certificate

def parse(spec):
    if not isinstance(spec,dict) or set(spec)!={"edges","start","energy_step_j","capacity_j","reserve_j","charge_w","discharge_w","eta_charge","eta_discharge"}:
        raise ValueError("unexpected input fields")
    unit,cap,res,charge,discharge,ec,ed=[q(spec[k]) for k in ("energy_step_j","capacity_j","reserve_j","charge_w","discharge_w","eta_charge","eta_discharge")]
    if unit<=0 or not 0<=res<=cap or min(charge,discharge)<0 or not 0<ec<=1 or not 0<ed<=1:
        raise ValueError("invalid storage capacity, grid, rate or efficiency")
    capacity=cap-res
    n=capacity//unit
    if n+(n*unit!=capacity)>1024:raise ValueError("too many energy intervals")
    grid=[i*unit for i in range(n+1)]
    if grid[-1]!=capacity:grid.append(capacity)
    start=spec["start"]
    key=lambda x:type(x) is str and re.fullmatch(r"[A-Za-z0-9_-]{1,32}",x)
    if not key(start) or not isinstance(spec["edges"],list) or not 1<=len(spec["edges"])<=32:
        raise ValueError("invalid start or profile count")
    edges=[]; labels=set(); duration=None; step_count=0
    for item in spec["edges"]:
        if not isinstance(item,dict) or set(item)!={"id","from","to","segments"}:
            raise ValueError("bad edge record")
        label,a,b,raw=(item[k] for k in ("id","from","to","segments"))
        if not all(key(x) for x in (label,a,b)) or label in labels or not isinstance(raw,list) or not 1<=len(raw)<=32:
            raise ValueError("bad edge identifiers or segments")
        labels.add(label)
        rows=[]
        for r in raw:
            if not isinstance(r,list) or len(r)!=5:raise ValueError("expected duration, generation, retention, mandatory load and duty fraction")
            t,g,k,m,u=map(q,r)
            if t<=0 or min(g,m)<0 or not 0<k<=1 or not 0<=u<=1:
                raise ValueError("invalid segment values")
            rows.append((t,g,k,m,u))
        dt=sum(x[0] for x in rows)
        if duration is not None and duration!=dt:raise ValueError("edge times must agree")
        duration=dt; step_count+=len(rows)
        edges.append((label,a,b,rows))
    supported={a for _,a,_,_ in edges}; nodes=supported|{b for _,_,b,_ in edges}
    if start not in supported or nodes!=supported or len(nodes)>16 or step_count*len(grid)>60000:
        raise ValueError("unknown start, terminal node or excessive graph cost")
    reachable={start}
    while True:
        new=reachable|{b for _,a,b,_ in edges if a in reachable}
        if new==reachable:break
        reachable=new
    edges=[e for e in edges if e[1] in reachable]
    if not any(u for _,_,_,rows in edges for _,_,_,_,u in rows):raise ValueError("no reachable optional work windows")
    return edges,grid,start,charge,discharge,ec,ed

def dispatch(rows,rating_mw,charge,discharge,ec,ed):
    pk=F(rating_mw,1000)
    values=[]
    for t,g,r,mandatory,duty in rows:
        net=g-mandatory-pk*duty
        if net<-discharge:return None
        delta=min(net,charge)*ec if net>=0 else net/ed
        values.append((r,t*delta))
    return values

def solve(spec):
    edges,grid,start,charge,discharge,ec,ed=parse(spec)
    def check(mw,up):
        return certificate([(name,a,b,dispatch(r,mw,charge,discharge,ec,ed)) for name,a,b,r in edges],grid,up,start)
    result={"grid_states":len(grid),"usable_capacity_j":str(grid[-1]),"reachable_edges":[e[0] for e in edges]}
    b0=check(0,False);p0=check(0,True)
    if not p0["feasible"]:
        return result|{"status":"mandatory_load_infeasible","optimistic_base":p0}
    if not b0["feasible"]:
        return result|{"status":"mandatory_load_not_certified_at_this_grid","optimistic_base":p0,"conservative_base":b0}
    # At least one reachable workload slot exceeds even instantaneous bus discharge above this ceiling.
    limits=[(g+discharge-m)*1000/u for _,_,_,rows in edges for _,g,_,m,u in rows if u]
    cap=min(limits)//1
    if cap<0:raise ArithmeticError("certified baseline violates a reachable discharge limit")
    def boundary(up,lo=0):
        hi=cap+1
        while hi-lo>1:
            mid=(lo+hi)//2
            if check(mid,up)["feasible"]:lo=mid
            else:hi=mid
        return lo
    lower=boundary(False); upper=boundary(True,lower)
    witness=check(lower,False); exclusion=check(upper+1,True)
    if not witness["feasible"] or exclusion["feasible"]:raise ArithmeticError("invalid reserve certificate")
    work={}
    for name,_,_,rows in edges:
        duration=sum(t*u for t,_,_,_,u in rows)
        work[name]={"duty_weighted_seconds":str(duration),"guaranteed_useful_j":str(F(lower,1000)*duration)}
    return result|{"status":"certified_exact" if lower==upper else "certified_interval","lower_optional_mw":lower,
                   "upper_optional_mw":upper,"gap_mw":upper-lower,"guaranteed_work_by_edge":work,
                   "lower_witness":witness,"first_impossible_mw":upper+1,"upper_exclusion":exclusion}

def main():
    try:
        if len(sys.argv)!=2:raise ValueError("provide JSON case path")
        with Path(sys.argv[1]).open("rb") as fd:raw=fd.read(65537)
        if len(raw)>65536:raise ValueError("case exceeds 64 KiB")
        print(json.dumps(solve(json.loads(raw)),indent=2,sort_keys=True))
        return 0
    except (ValueError,OSError,RecursionError) as e:
        print(f"dutyslot: {e}",file=sys.stderr)
        return 2
if __name__=="__main__":raise SystemExit(main())
