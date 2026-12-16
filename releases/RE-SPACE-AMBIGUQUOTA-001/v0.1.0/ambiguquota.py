"""Certify optional orbital work when the observed label can be ambiguous."""
from itertools import product
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from commonquota import parse,maps
from orbitbracket import edge_map
from orbitquota import ident,whole


def envelope(records, partitions, grid, profiles, upward):
    best={policy:{label:[(-1,None)]*len(grid) for label in groups}
          for policy,groups in partitions.items()}
    results={}
    for reward in sorted(records,reverse=True):
        for menu,seq in records[reward]:
            endpoints={tag:edge_map(rows,grid,upward) if rows is not None else [-1]*len(grid)
                       for tag,_,_,rows in seq}
            for mode,groups in partitions.items():
                if mode in results:continue
                for label, tags in groups.items():
                    row=best[mode][label]
                    for i,ends in enumerate(zip(*(endpoints[tag] for tag in tags))):
                        worst=min(ends)
                        if worst>row[i][0]:
                            row[i]=(worst,(menu,ends))
        for mode,groups in partitions.items():
            if mode in results:continue
            for i,start in enumerate(grid):
                if all(best[mode][k][i][0]>=i for k in groups):
                    dispatch={}
                    for label,tags in groups.items():
                        _,(menu,ends)=best[mode][label][i]
                        dispatch[label]={"menu":menu,
                              "terminal_energy_j":{tag:str(grid[end]) for tag,end in zip(tags,ends)}}
                    results[mode]={"reward":reward,"common_start_j":str(start),"dispatch":dispatch}
                    break
        if len(results)==len(partitions):break
    return results


def solve(spec):
    if not isinstance(spec,dict) or not {"signal_support","deadline_quotas"}<=spec.keys():
        raise ValueError("provide signal_support and deadline_quotas")
    raw={k:v for k,v in spec.items() if k not in {"signal_support","deadline_quotas"}}
    slots,profiles,quotas,grid,c,d,ec,ed,menu_count=parse(raw)
    observed=spec["signal_support"]
    if not isinstance(observed,dict) or set(observed)!=set(profiles):
        raise ValueError("each profile must declare its nonempty signal support")
    offers={}
    for tag,labels in sorted(observed.items()):
        if not isinstance(labels,list) or not 1<=len(labels)<=4:
            raise ValueError("expected one to four labels per profile")
        clean=sorted(ident(x) for x in labels)
        if len(set(clean))!=len(clean):raise ValueError("duplicate profile-label incidence")
        offers[tag]=clean
    if sum(map(len,offers.values()))>16:
        raise ValueError("expected at most 16 profile-label incidences")

    def inverse(skip=None):
        groups={}
        for tag,labels in offers.items():
            for label in labels:
                if skip!=(tag,label):groups.setdefault(label,[]).append(tag)
        return dict(sorted(groups.items()))

    groups=inverse()
    if len(groups)>8:raise ValueError("expected at most eight observed labels")
    partition={"none":{"all":sorted(profiles)},"ambiguous":groups,
               "full":{tag:[tag] for tag in sorted(profiles)}}
    variants={}
    for tag,labels in offers.items():
        if len(labels)<=1:continue
        for label in labels:
            name=f"refine_{len(variants)}"
            variants[name]=(tag,label)
            partition[name]=inverse((tag,label))
    if menu_count*len(grid)*sum(sum(map(len,g.values())) for g in partition.values())>5000000:
        raise ValueError("signal portfolio exceeds computational bound")
    deadlines=spec["deadline_quotas"]
    if not isinstance(deadlines,dict) or not deadlines.keys()<={s[0] for s in slots}:
        raise ValueError("deadline must identify a slot")
    for deadlines_at_slot in deadlines.values():
        if not isinstance(deadlines_at_slot,dict) or not deadlines_at_slot.keys()<=quotas.keys():
            raise ValueError("deadline credit must use declared quota")
        for value in deadlines_at_slot.values():
            whole(value,1000)

    base=maps(slots,profiles,[0]*len(slots),c,d,ec,ed)
    m={"none":partition["none"]}
    controls={0:[({},base)]}
    if not envelope(controls,m,grid,profiles,False):
        return {"status":"mandatory_baseline_grid_inconclusive" if envelope(controls,m,grid,profiles,True)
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
    low=envelope(records,partition,grid,profiles,False)
    high=envelope(records,partition,grid,profiles,True)
    modes={}
    for mode in ("none","ambiguous","full"):
        p=low.get(mode)
        l=p["reward"] if p else None
        h=high[mode]["reward"] if mode in high else None
        if l is not None and (h is None or l>h):
            raise ArithmeticError("invalid outward bounds")
        flag="quota_impossible" if h is None else "quota_grid_inconclusive" if l is None else "reward_exact" if l==h else "reward_interval"
        modes[mode]={"status":flag,"reward_lower":l,"reward_upper":h,"lower_policy":p}
    original=modes["ambiguous"]["reward_upper"]
    refined=[]
    for mode,(tag,label) in variants.items():
        l=low.get(mode,{}).get("reward")
        h=high.get(mode,{}).get("reward")
        if l is not None and (h is None or l>h):
            raise ArithmeticError("invalid refinement bounds")
        refined.append({"exclude_profile":tag,"exclude_label":label, "reward_lower":l,"reward_upper":h,
                        "gain_certified_at_least":max(0,l-original) if l is not None and original is not None else None})
    return {"status":"analyzed","modes":modes,"single_incidence_refinements":refined,
            "signal_profile_sets":groups,"menu_count":menu_count,
            "quota_and_deadline_menu_count":feasible_menu_count,"energy_grid_states":len(grid)}



def main():
    try:
        if len(sys.argv)!=2:raise ValueError("provide case path")
        with Path(sys.argv[1]).open("rb") as f:raw=f.read(65537)
        if len(raw)>65536:raise ValueError("case too large")
        print(json.dumps(solve(json.loads(raw)),sort_keys=True,indent=2));return 0
    except (ValueError,OSError,RecursionError) as err:
        print(f"ambiguquota: {err}",file=sys.stderr);return 2

if __name__=="__main__":raise SystemExit(main())
