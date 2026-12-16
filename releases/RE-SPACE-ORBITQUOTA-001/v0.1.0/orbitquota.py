"""Plan a small exact repeating-orbit workload with mandatory loads and service quotas."""
from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path
import re
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from retainbuffer import q,periodic

def shape(x,keys):
    if not isinstance(x,dict) or set(x)!=set(keys.split()):raise ValueError("unexpected case fields")
def ident(s):
    if type(s) is not str or re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]{0,31}",s) is None:
        raise ValueError("invalid label")
    return s
def whole(x,largest):
    if type(x) is not int or not 0<=x<=largest:raise ValueError("invalid bounded whole number")
    return x

def solve(spec):
    shape(spec,"capacity_j reserve_j charge_w discharge_w eta_charge eta_discharge quotas segments")
    cap,res,charge,discharge,ce,de=[q(spec[k]) for k in ("capacity_j","reserve_j","charge_w","discharge_w","eta_charge","eta_discharge")]
    if not 0<=res<=cap or min(charge,discharge)<0 or not 0<ce<=1 or not 0<de<=1:
        raise ValueError("invalid storage reserve, rates or efficiency")
    if not isinstance(spec["quotas"],dict) or not 1<=len(spec["quotas"])<=4:
        raise ValueError("provide one to four explicit quotas")
    quota={ident(k):whole(v,1000) for k,v in spec["quotas"].items()}
    rows=spec["segments"]
    if not isinstance(rows,list) or not 1<=len(rows)<=12:raise ValueError("provide one to twelve orbit segments")
    segs=[]; seen=set(); combinations=1; duration=F(0)
    baseline_rows=[]
    for seg in rows:
        shape(seg,"id duration_s generation_w retention mandatory_w choices")
        sid=ident(seg["id"])
        if sid in seen:raise ValueError("duplicate segment")
        seen.add(sid)
        t,g,keep,mandatory=[q(seg[x]) for x in ("duration_s","generation_w","retention","mandatory_w")]
        if t<=0 or min(g,mandatory)<0 or not 0<keep<=1:
            raise ValueError("invalid generation, duration, demand or retention")
        if not isinstance(seg["choices"],list) or not 1<=len(seg["choices"])<=5:
            raise ValueError("provide one to five menu alternatives per segment")
        duration+=t
        def delta(net):
            if net<-discharge:return None
            return (keep,t*(min(net,charge)*ce if net>=0 else net/de))
        baseline_rows.append(delta(g-mandatory))
        combinations*=len(seg["choices"])
        choices={}
        for c in seg["choices"]:
            shape(c,"id extra_w credits reward")
            name=ident(c["id"])
            if name in choices:raise ValueError("duplicate choice")
            extra=q(c["extra_w"]); reward=whole(c["reward"],10**6)
            if extra<0 or not isinstance(c["credits"],dict) or not c["credits"].keys()<=quota.keys():
                raise ValueError("invalid extra demand or undocumented service credit")
            credits={k:whole(v,1000) for k,v in c["credits"].items()}
            choices[name]=(reward,credits,t*extra,delta(g-mandatory-extra))
        # Exact mandatory-only counterfactual must itself be an available choice.
        # It cannot grant reward or quota.
        if not any(c[0]==0 and not any(c[1].values()) and c[2]==0 for c in choices.values()):
            raise ValueError("each segment needs a zero-work mandatory-only choice")
        segs.append((sid,choices))
    if combinations*len(segs)**2>500000:
        raise ValueError("case exceeds exact-search budget")
    usable=cap-res
    baseline=periodic(None if None in baseline_rows else baseline_rows,usable)
    if not baseline["feasible"]:
        return {"status":"mandatory_load_infeasible","baseline":baseline,"menu_count":combinations}
    key=None;winner=None;ct={"quota_ineligible":0,"discharge_limit":0,"storage_or_cycle_balance":0,"feasible":0}
    for labels in product(*(tuple(sorted(d)) for _,d in segs)):
        choices=[d[v] for (_,d),v in zip(segs,labels)]
        credits={q:sum(c[1].get(q,0) for c in choices) for q in sorted(quota)}
        if any(credits[q]<v for q,v in quota.items()):ct["quota_ineligible"]+=1;continue
        if any(c[3] is None for c in choices):ct["discharge_limit"]+=1;continue
        evaluated=periodic([c[3] for c in choices],usable)
        if not evaluated["feasible"]:ct["storage_or_cycle_balance"]+=1;continue
        ct["feasible"]+=1
        reward=sum(c[0] for c in choices)
        k=(-reward,F(evaluated["required_usable_j"]),labels)
        if key is None or k<key:
            key=k
            winner={"reward":reward,"credits":credits,"work_j":str(sum(c[2] for c in choices)),
              "schedule":{sid:label for (sid,_),label in zip(segs,labels)},"cycle":evaluated}
    if sum(ct.values())!=combinations:raise ArithmeticError("incomplete schedule accounting")
    return {"status":"feasible_optimum" if winner else "no_quota_feasible_menu_schedule","menu_count":combinations,
            "counts":ct,"duration_s":str(duration),"mandatory_only_cycle":baseline,"winner":winner}

def main():
    try:
        if len(sys.argv)!=2:raise ValueError("provide JSON case file")
        with Path(sys.argv[1]).open("rb") as fd:raw=fd.read(65537)
        if len(raw)>65536:raise ValueError("case exceeds 64 KiB")
        print(json.dumps(solve(json.loads(raw)),indent=2,sort_keys=True))
        return 0
    except (OSError,ValueError,RecursionError) as exc:
        print("orbitquota:",exc,file=sys.stderr)
        return 2
if __name__=="__main__":raise SystemExit(main())
