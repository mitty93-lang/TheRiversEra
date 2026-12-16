"""Exact fail-safe load boundary for periodic storage with switching orbit profiles."""
from fractions import Fraction as F
from pathlib import Path
import json
import re
import sys

# Shared, previously qualified interval converter from RetainBuffer.
sys.path.insert(0,str(Path(__file__).resolve().parent))
from retainbuffer import apply_load,q

def scenario_requirement(rows, cap):
    if rows is None:
        return None, "discharge_rating"
    need=F(0)
    for a,delta in reversed(rows):
        need=max(F(0),(need-delta)/a)
        if need>cap:
            return None,"usable_capacity"
    return need,None

def forward(rows, cap, start):
    s=start
    states=[s]
    for a,d in rows:
        s=min(cap,a*s+d)
        if s<0:
            raise ArithmeticError("required reserve failed forward")
        states.append(s)
    return states

def assess(profiles, cap):
    needed={}
    for name,rows in profiles:
        x,err=scenario_requirement(rows,cap)
        if err:
            return {"feasible":False,"profile":name,"reason":err}
        needed[name]=x
    lower=max(needed.values())
    traces={}
    for name,rows in profiles:
        states=forward(rows,cap,lower)
        if states[-1]<lower:
            return {"feasible":False,"profile":name,"reason":"switching_reserve_not_restored",
                    "required_common_start_j":str(lower),"ending_j":str(states[-1]),
                    "one_cycle_minima_j":{k:str(v) for k,v in needed.items()}}
        traces[name]=list(map(str,states))
    return {"feasible":True,"common_start_j":str(lower),"states_above_reserve_j":traces,
            "one_cycle_minima_j":{k:str(v) for k,v in needed.items()}}

def solve(cfg):
    if not isinstance(cfg,dict) or set(cfg)!={"profiles","capacity_j","reserve_j","charge_w","discharge_w","eta_charge","eta_discharge"}:
        raise ValueError("unexpected input fields")
    cap,res,c,d,ec,ed=(q(cfg[k]) for k in ("capacity_j","reserve_j","charge_w","discharge_w","eta_charge","eta_discharge"))
    if not 0<=res<=cap or min(c,d)<0 or not 0<ec<=1 or not 0<ed<=1:
        raise ValueError("invalid storage or rating")
    raw=cfg["profiles"]
    if not isinstance(raw,list) or not 1<=len(raw)<=32:
        raise ValueError("one to 32 profiles required")
    profiles=[]
    names=set()
    duration=None
    for p in raw:
        if not isinstance(p,dict) or set(p)!={"name","segments"} or type(p["name"]) is not str:
            raise ValueError("expected profile name and segments")
        name,steps=p["name"],p["segments"]
        if not re.fullmatch(r"[A-Za-z0-9_-]{1,40}",name) or name in names:
            raise ValueError("invalid or duplicate profile name")
        if not isinstance(steps,list) or not 1<=len(steps)<=96:
            raise ValueError("invalid segment count")
        seg=[]
        for row in steps:
            if not isinstance(row,list) or len(row)!=3:
                raise ValueError("expected duration, generation and retention")
            t,g,a=map(q,row)
            if t<=0 or g<0 or not 0<a<=1:
                raise ValueError("invalid segment values")
            seg.append((t,g,a))
        total=sum(r[0] for r in seg)
        if duration is None:
            duration=total
        elif total!=duration:
            raise ValueError("profiles must cover the same cycle duration")
        profiles.append((name,seg))
        names.add(name)
    usable=cap-res
    def at(mw):
        return assess([(name,apply_load(rows,F(mw,1000),c,d,ec,ed)) for name,rows in profiles],usable)
    lo,hi=0,int(max(g for _,rows in profiles for _,g,_ in rows)*1000)+1
    while hi-lo>1:
        mid=(lo+hi)//2
        if at(mid)["feasible"]:lo=mid
        else:hi=mid
    return {"maximum_load_mw":lo,"maximum":at(lo),"next_load_mw":lo+1,"next":at(lo+1)}

def main():
    try:
        if len(sys.argv)!=2:raise ValueError("provide JSON path")
        with Path(sys.argv[1]).open("rb") as f:data=f.read(65537)
        if len(data)>65536:raise ValueError("input exceeds 64 KiB")
        print(json.dumps(solve(json.loads(data)),indent=2))
        return 0
    except (OSError,ValueError,RecursionError) as e:
        print(f"orbitmenuguard: {e}",file=sys.stderr)
        return 2
if __name__=="__main__":raise SystemExit(main())
