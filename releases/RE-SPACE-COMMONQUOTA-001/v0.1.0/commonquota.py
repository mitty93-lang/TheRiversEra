"""Certify a fixed elective-work quota schedule under arbitrary orbit-profile switching."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import json
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from orbitquota import shape,whole,ident
from orbitbracket import certificate
from retainbuffer import q

def parse(s):
    shape(s,"capacity_j reserve_j charge_w discharge_w eta_charge eta_discharge energy_step_j quotas slots profiles")
    cap,res,c,d,ec,ed,step=[q(s[k]) for k in ("capacity_j","reserve_j","charge_w","discharge_w","eta_charge","eta_discharge","energy_step_j")]
    if not 0<=res<=cap or min(c,d)<0 or not 0<ec<=1 or not 0<ed<=1 or step<=0:raise ValueError("invalid storage values")
    n=(cap-res)//step
    if n+((cap-res)!=n*step)>512:raise ValueError("energy grid too large")
    grid=[i*step for i in range(n+1)]
    if grid[-1]!=cap-res:grid.append(cap-res)
    quota=s["quotas"]
    if not isinstance(quota,dict) or not 1<=len(quota)<=4:raise ValueError("expected one to four quotas")
    wanted={ident(k):whole(v,1000) for k,v in quota.items()}
    if not isinstance(s["slots"],list) or not 1<=len(s["slots"])<=10:
        raise ValueError("expected one to ten slots")
    slots=[];slots_seen=set();menus=1
    for slot in s["slots"]:
        shape(slot,"id duration_s mandatory_w choices")
        k=ident(slot["id"]);t,m=q(slot["duration_s"]),q(slot["mandatory_w"])
        if k in slots_seen or t<=0 or m<0 or not isinstance(slot["choices"],list) or not 1<=len(slot["choices"])<=4:
            raise ValueError("invalid slot")
        slots_seen.add(k);opts={}
        for x in slot["choices"]:
            shape(x,"id extra_w credits reward")
            xk=ident(x["id"]);e=q(x["extra_w"]);r=whole(x["reward"],10**6)
            if xk in opts or e<0 or not isinstance(x["credits"],dict) or not x["credits"].keys()<=wanted.keys():
                raise ValueError("invalid menu option")
            opts[xk]=(e,{a:whole(b,1000) for a,b in x["credits"].items()},r)
        if not any(e==0 and not any(b.values()) and r==0 for e,b,r in opts.values()):raise ValueError("missing zero-work option")
        slots.append((k,t,m,opts));menus*=len(opts)
    if not isinstance(s["profiles"],list) or not 1<=len(s["profiles"])<=8:raise ValueError("expected one to eight profiles")
    profiles={}
    for item in s["profiles"]:
        shape(item,"id phases")
        tag=ident(item["id"]);p=item["phases"]
        if tag in profiles or not isinstance(p,list) or len(p)!=len(slots):raise ValueError("invalid profile length or identity")
        values=[]
        for seg in p:
            if not isinstance(seg,list) or len(seg)!=2:raise ValueError("expected generation and retention per profile slot")
            g,r=map(q,seg)
            if g<0 or not 0<r<=1:raise ValueError("invalid profile parameters")
            values.append((g,r))
        profiles[tag]=values
    if menus*len(slots)*len(profiles)*len(grid)>1500000:raise ValueError("portfolio exceeds bounded work budget")
    return slots,profiles,wanted,grid,c,d,ec,ed,menus

def maps(slots,profiles,load,charge,discharge,ec,ed):
    edges=[]
    for k,p in profiles.items():
        seq=[]
        for (_,t,m,_),(g,r),e in zip(slots,p,load):
            net=g-m-e
            if net<-discharge:
                seq=None
                break
            x=min(net,charge)*ec if net>=0 else net/ed
            seq.append((r,x*t))
        edges.append((k,"start","start",seq))
    return edges

def solve(s):
    slots,profiles,wanted,grid,c,d,ec,ed,menus=parse(s)
    base=maps(slots,profiles,[F(0)]*len(slots),c,d,ec,ed)
    bc=certificate(base,grid,False,"start")
    if not bc["feasible"]:
        bo=certificate(base,grid,True,"start")
        return {"status":"mandatory_baseline_grid_inconclusive" if bo["feasible"] else "mandatory_baseline_infeasible",
                "mandatory_lower":bc,"mandatory_upper":bo,"menu_count":menus}
    pessimistic=None;best=None; optimistic=None; counts={"quota_rejected":0,"rate_rejected":0,"robust_certified":0,"grid_unresolved":0,"optimistic_rejected":0}
    for choices in product(*(sorted(o) for _,_,_,o in slots)):
        values=[o[label] for (_,_,_,o),label in zip(slots,choices)]
        credits={q:sum(x[1].get(q,0) for x in values) for q in sorted(wanted)}
        if any(credits[q]<v for q,v in wanted.items()):
            counts["quota_rejected"]+=1;continue
        edges=maps(slots,profiles,[x[0] for x in values],c,d,ec,ed)
        if any(rows is None for _,_,_,rows in edges):
            counts["rate_rejected"]+=1;continue
        reward=sum(x[2] for x in values)
        lo=certificate(edges,grid,False,"start")
        if lo["feasible"]:
            counts["robust_certified"]+=1
            k=(reward,-F(lo["least_energy_j"]["start"]))
            if pessimistic is None or k>pessimistic:
                pessimistic=k
                best={"reward":reward,"credits":credits,"choices":[{"slot":slot[0],"menu":name} for slot,name in zip(slots,choices)],
                "work_j":str(sum(slot[1]*x[0] for slot,x in zip(slots,values))),"common_reserve_certificate":lo}
            optimistic=max(optimistic if optimistic is not None else reward,reward)
            continue
        if certificate(edges,grid,True,"start")["feasible"]:
            counts["grid_unresolved"]+=1
            optimistic=max(optimistic if optimistic is not None else reward,reward)
        else:counts["optimistic_rejected"]+=1
    if sum(counts.values())!=menus:raise ArithmeticError("incomplete search accounting")
    status=("quota_impossible" if optimistic is None else "quota_grid_inconclusive" if not best else "reward_exact" if best["reward"]==optimistic else "reward_interval")
    return {"status":status,"menu_count":menus,"counts":counts,"profiles":sorted(profiles),
            "energy_grid_states":len(grid),"reward_lower":None if best is None else best["reward"],"reward_upper":optimistic,"winner":best}

def main():
    try:
        if len(sys.argv)!=2:raise ValueError("provide JSON case path")
        with Path(sys.argv[1]).open("rb") as f:raw=f.read(65537)
        if len(raw)>65536:raise ValueError("case too large")
        print(json.dumps(solve(json.loads(raw)),indent=2,sort_keys=True))
        return 0
    except (OSError,ValueError,RecursionError) as e:
        print("commonquota:",e,file=sys.stderr)
        return 2
if __name__=="__main__":raise SystemExit(main())
