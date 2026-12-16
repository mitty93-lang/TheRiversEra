"""Certify optional work when coarse observation arrives after irrevocable actions."""
from itertools import product
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from commonquota import parse,maps
from orbitbracket import edge_map
from orbitquota import ident,whole


def envelope(records, partitions, grid, upward):
    # A mode groups physical profiles by observable prefix/suffix information.
    # For delayed observation, every class must use menus with the SAME prefix.
    best={mode:{} for mode in partitions}
    results={}
    for reward in sorted(records,reverse=True):
        for menu,seq in records[reward]:
            names=tuple(menu.get("choices",{}).values())
            endpoints={tag:edge_map(rows,grid,upward) for tag,_,_,rows in seq}
            for mode,(groups,must_commit) in partitions.items():
                if mode in results:continue
                prefix=names[:must_commit]
                if prefix not in best[mode]:
                    best[mode][prefix]={label:[(-1,None)]*len(grid) for label in groups}
                for label,tags in groups.items():
                    row=best[mode][prefix][label]
                    for i,ends in enumerate(zip(*(endpoints[tag] for tag in tags))):
                        worst=min(ends)
                        if worst>row[i][0]:
                            row[i]=(worst,(menu,ends))
        for mode,(groups,must_commit) in partitions.items():
            if mode in results:continue
            for i,start in enumerate(grid):
                witness=None
                for prefix,by_class in sorted(best[mode].items()):
                    if not all(by_class[label][i][0]>=i for label in groups):continue
                    dispatch={}
                    for label,tags in groups.items():
                        _,(menu,ends)=by_class[label][i]
                        dispatch[label]={"menu":menu,
                            "terminal_energy_j":{tag:str(grid[end]) for tag,end in zip(tags,ends)}}
                    witness={"reward":reward,"common_start_j":str(start),
                             "common_prefix":list(prefix),"dispatch":dispatch}
                    break
                if witness is not None:
                    results[mode]=witness
                    break
        if len(results)==len(partitions):break
    return results


def solve(spec):
    if not isinstance(spec,dict) or not {"observation_classes","deadline_quotas","reveal_after_slots"}<=spec.keys():
        raise ValueError("provide observation_classes, deadline_quotas and reveal_after_slots")
    raw={k:v for k,v in spec.items() if k not in {"observation_classes","deadline_quotas","reveal_after_slots"}}
    slots,profiles,quotas,grid,c,d,ec,ed,menu_count=parse(raw)
    reveal=whole(spec["reveal_after_slots"],len(slots))
    if menu_count>256:raise ValueError("menu portfolio exceeds 256")
    observed=spec["observation_classes"]
    if not isinstance(observed,dict) or set(observed)!=set(profiles):
        raise ValueError("every profile must have one observation class")
    groups={}
    for tag in sorted(profiles):
        groups.setdefault(ident(observed[tag]),[]).append(tag)
    partition={"never":({"all":sorted(profiles)},0),
               "delayed":(groups,reveal),"early":(groups,0)}
    deadlines=spec["deadline_quotas"]
    if not isinstance(deadlines,dict) or not deadlines.keys()<={s[0] for s in slots}:
        raise ValueError("deadline must identify a slot")
    for deadlines_at_slot in deadlines.values():
        if not isinstance(deadlines_at_slot,dict) or not deadlines_at_slot.keys()<=quotas.keys():
            raise ValueError("deadline credit must use declared quota")
        for value in deadlines_at_slot.values():
            whole(value,1000)

    base=maps(slots,profiles,[0]*len(slots),c,d,ec,ed)
    m={"never":partition["never"]}
    controls={0:[({},base)]}
    if not envelope(controls,m,grid,False):
        return {"status":"mandatory_baseline_grid_inconclusive" if envelope(controls,m,grid,True)
                else "mandatory_baseline_infeasible","modes":None}

    records={}
    feasible_menu_count=0
    for names in product(*(sorted(choices) for _,_,_,choices in slots)):
        credits=dict.fromkeys(quotas,0)
        reward=0
        load=[]
        for (slot,_,_,choices),name in zip(slots,names):
            extra,update,points=choices[name]
            for k,v in update.items():credits[k]+=v
            if any(credits[k]<v for k,v in deadlines.get(slot,{}).items()):break
            load.append(extra)
            reward+=points
        if len(load)!=len(slots) or any(credits[k]<v for k,v in quotas.items()):
            continue
        feasible_menu_count+=1
        seq=maps(slots,profiles,load,c,d,ec,ed)
        menu={"choices":dict(zip((s[0] for s in slots),names)),"credits":credits,
              "reward":reward,"work_j":str(sum(s[1]*x for s,x in zip(slots,load)))}
        records.setdefault(reward,[]).append((menu,seq))
    low=envelope(records,partition,grid,False)
    high=envelope(records,partition,grid,True)
    modes={}
    for mode in partition:
        p=low.get(mode)
        l=p["reward"] if p else None
        h=high[mode]["reward"] if mode in high else None
        if l is not None and (h is None or l>h):
            raise ArithmeticError("invalid outward bounds")
        flag="quota_impossible" if h is None else "quota_grid_inconclusive" if l is None else "reward_exact" if l==h else "reward_interval"
        modes[mode]={"status":flag,"reward_lower":l,"reward_upper":h,"lower_policy":p}
    return {"status":"analyzed","modes":modes,"reveal_after_slots":reveal,"menu_count":menu_count,
            "quota_and_deadline_menu_count":feasible_menu_count,"energy_grid_states":len(grid)}


def main():
    try:
        if len(sys.argv)!=2:raise ValueError("provide case path")
        with Path(sys.argv[1]).open("rb") as f:raw=f.read(65537)
        if len(raw)>65536:raise ValueError("case too large")
        print(json.dumps(solve(json.loads(raw)),sort_keys=True,indent=2));return 0
    except (ValueError,OSError,RecursionError) as err:
        print(f"delayquota: {err}",file=sys.stderr);return 2

if __name__=="__main__":raise SystemExit(main())
