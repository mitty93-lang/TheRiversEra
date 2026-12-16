"""Exact periodic electrical storage with bounded bus power and interval retention."""
from fractions import Fraction as F
from pathlib import Path
import json
import re
import sys

def q(x):
    if type(x) is int and abs(x)<=10**9:
        return F(x)
    if type(x) is str and re.fullmatch(r"-?[0-9]{1,10}(?:/[1-9][0-9]{0,8}|\.[0-9]{1,8})?",x):
        return F(x)
    raise ValueError("use bounded integers or rational strings")

def apply_load(segments, load, charge, discharge, ec, ed):
    rows=[]
    for duration,generation,retain in segments:
        net=generation-load
        if net < -discharge:
            return None
        effective=min(net,charge)*ec if net>=0 else net/ed
        rows.append((retain,effective*duration))
    return rows

def periodic(rows,capacity):
    if rows is None:
        return {"feasible":False,"reason":"discharge_rating"}
    n=len(rows)
    needed=[]
    for i in range(n):
        a=F(1); b=F(0); minimum=F(0)
        for loss, delta in (rows+rows)[i:i+n]:
            a=loss*a
            b=loss*b+delta
            minimum=max(minimum,-b/a)
        if a*minimum+b<minimum:
            return {"feasible":False,"reason":"retention_or_energy_balance","boundary":i}
        needed.append(minimum)
    required=max(needed)
    if required>capacity:
        return {"feasible":False,"reason":"usable_capacity","required_usable_j":str(required)}
    states=needed+needed[:1]
    loss=[]; spill=[]
    for i,(a,b) in enumerate(rows):
        loss.append((1-a)*states[i])
        spill.append(a*states[i]+b-states[i+1])
    if any(not 0<=s<=max(b,0) for s,(_,b) in zip(spill,rows)) or sum(loss)+sum(spill)!=sum(b for _,b in rows):
        raise ArithmeticError("invalid storage witness")
    return {"feasible":True,"required_usable_j":str(required),"usable_states_j":list(map(str,states)),
            "retention_loss_j":list(map(str,loss)),"unused_storage_side_surplus_j":list(map(str,spill))}

def solve(spec):
    if not isinstance(spec,dict) or set(spec)!={"segments","capacity_j","reserve_j","charge_w","discharge_w","eta_charge","eta_discharge"}:
        raise ValueError("unexpected input fields")
    cap,res,charge,discharge,ec,ed=(q(spec[k]) for k in ("capacity_j","reserve_j","charge_w","discharge_w","eta_charge","eta_discharge"))
    if not 0<=res<=cap or charge<0 or discharge<0 or not 0<ec<=1 or not 0<ed<=1:
        raise ValueError("invalid capacity, reserve, rating or efficiency")
    if not isinstance(spec["segments"],list) or not 1<=len(spec["segments"])<=96:
        raise ValueError("invalid segment count")
    segments=[]
    for row in spec["segments"]:
        if not isinstance(row,list) or len(row)!=3:
            raise ValueError("each segment needs duration, generation and retention")
        t,g,a=map(q,row)
        if t<=0 or g<0 or not 0<a<=1:
            raise ValueError("invalid duration, generation or retention")
        segments.append((t,g,a))
    def result(mw):
        return periodic(apply_load(segments,F(mw,1000),charge,discharge,ec,ed),cap-res)
    lo,hi=0,int(max(r[1] for r in segments)*1000)+1
    while hi-lo>1:
        mid=(lo+hi)//2
        if result(mid)["feasible"]:
            lo=mid
        else:
            hi=mid
    return {"maximum_load_mw":lo,"maximum":result(lo),"next_load_mw":lo+1,"next":result(lo+1)}

def main():
    try:
        if len(sys.argv)!=2:
            raise ValueError("provide a JSON input path")
        with Path(sys.argv[1]).open("rb") as f:
            raw=f.read(16385)
        if len(raw)>16384:
            raise ValueError("input exceeds 16 KiB")
        print(json.dumps(solve(json.loads(raw)),indent=2))
        return 0
    except (ValueError,OSError,RecursionError) as e:
        print(f"retainbuffer: {e}",file=sys.stderr)
        return 2

if __name__=="__main__":
    raise SystemExit(main())
