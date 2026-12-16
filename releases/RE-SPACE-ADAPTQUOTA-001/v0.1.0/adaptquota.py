"""Certify one per-profile menu policy when the incoming whole orbit is known."""
import json
from itertools import product
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from commonquota import parse,maps
from orbitbracket import edge_map

def build_menus(slots,profiles,quotas,c,d,ec,ed):
    groups={}
    for names in product(*(sorted(choices) for _,_,_,choices in slots)):
        opts=[choices[n] for (_,_,_,choices),n in zip(slots,names)]
        credits={k:sum(x[1].get(k,0) for x in opts) for k in sorted(quotas)}
        if any(credits[k]<v for k,v in quotas.items()):continue
        reward=sum(x[2] for x in opts)
        seq=maps(slots,profiles,[x[0] for x in opts],c,d,ec,ed)
        if all(r is None for _,_,_,r in seq):continue
        desc={"reward":reward,"credits":credits,
              "choices":[{"slot":p[0],"menu":v} for p,v in zip(slots,names)],
              "work_j":str(sum(p[1]*x[0] for p,x in zip(slots,opts)))}
        groups.setdefault(reward,[]).append((desc,seq))
    return groups

def envelope(groups,profiles,grid,upward):
    # At each start state retain the action with the most stored energy after an entire orbit for this observed profile.
    best={k:[-1]*len(grid) for k in profiles}
    actions={k:[None]*len(grid) for k in profiles}
    for r in sorted(groups,reverse=True):
        for desc,seq in groups[r]:
            for tag,_,_,rows in seq:
                if rows is None:continue
                for start,end in enumerate(edge_map(rows,grid,upward)):
                    if end>best[tag][start]:
                        best[tag][start]=end
                        actions[tag][start]=desc
        for i,x in enumerate(grid):
            if all(best[k][i]>=i for k in profiles):
                return {"reward":r,"common_start_j":str(x),"dispatch":{k:{"menu":actions[k][i],
                        "model_end_j":str(grid[best[k][i]])} for k in sorted(profiles)}}
    return None

def solve(spec):
    slots,profiles,quotas,grid,c,d,ec,ed,menu_count=parse(spec)
    base=[(dict(reward=0,credits={},choices=[],work_j="0"),maps(slots,profiles,[0]*len(slots),c,d,ec,ed))]
    floor=bool(envelope({0:base},profiles,grid,False))
    ceil=bool(envelope({0:base},profiles,grid,True))
    if not floor:
        return {"status":"mandatory_baseline_grid_inconclusive" if ceil else "mandatory_baseline_infeasible",
                "reward_lower":None,"reward_upper":None}
    groups=build_menus(slots,profiles,quotas,c,d,ec,ed)
    lo=envelope(groups,profiles,grid,False)
    hi=envelope(groups,profiles,grid,True)
    lower=None if lo is None else lo["reward"]
    upper=None if hi is None else hi["reward"]
    if lower is not None and (upper is None or lower>upper):
        raise ArithmeticError("inconsistent outward bounds")
    status="quota_impossible" if hi is None else "quota_grid_inconclusive" if lo is None else "reward_exact" if lower==upper else "reward_interval"
    return {"status":status,"reward_lower":lower,"reward_upper":upper,"lower_policy":lo,
            "state_count":len(grid),"menu_count":menu_count,"profile_count":len(profiles)}

def main():
    try:
        if len(sys.argv)!=2:raise ValueError("provide JSON case path")
        with Path(sys.argv[1]).open("rb") as f:raw=f.read(65537)
        if len(raw)>65536:raise ValueError("case too large")
        print(json.dumps(solve(json.loads(raw)),indent=2,sort_keys=True))
        return 0
    except (OSError,ValueError,RecursionError) as e:
        print("adaptquota:",e,file=sys.stderr)
        return 2
if __name__=="__main__":raise SystemExit(main())
