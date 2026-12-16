"""Find a conservative storage reserve for every allowed orbital-profile transition."""
from bisect import bisect_left
from fractions import Fraction as F
from pathlib import Path
import json
import re
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from retainbuffer import apply_load,q

def step_map(rows,bins,unit):
    if rows is None:return [-1]*(bins+1)
    steps=[(a,d/unit) for a,d in rows]
    ends=[]
    for start in range(bins+1):
        state=start
        for a,d in steps:
            nxt=a*state+d
            if nxt<0:
                state=-1
                break
            state=min(bins,nxt//1)
        ends.append(state)
    if any(a>b for a,b in zip(ends,ends[1:])):
        raise ArithmeticError("forward transition not monotone")
    return ends

def invariant(graph,bins,unit):
    impossible=bins+1
    nodes=sorted({n for a,b,_ in graph for n in (a,b)})
    bound={n:0 for n in nodes}
    compiled=[(a,b,step_map(rows,bins,unit)) for a,b,rows in graph]
    n_iter=0
    while True:
        n_iter+=1
        next_={n:0 for n in nodes}
        for source,target,end in compiled:
            ask=bound[target]
            needed=impossible if ask==impossible else bisect_left(end,ask)
            next_[source]=max(next_[source],needed)
        if next_==bound:break
        if n_iter>len(nodes)*(bins+1)+1:
            raise ArithmeticError("finite grid invariant did not converge")
        bound=next_
    return bound,compiled,n_iter

def solve(spec):
    if not isinstance(spec,dict) or set(spec)!={"edges","start","energy_step_j","capacity_j","reserve_j","charge_w","discharge_w","eta_charge","eta_discharge"}:
        raise ValueError("unexpected input fields")
    unit,cap,res,charge,discharge,ec,ed=(q(spec[k]) for k in ("energy_step_j","capacity_j","reserve_j","charge_w","discharge_w","eta_charge","eta_discharge"))
    if unit<=0 or not 0<=res<=cap or min(charge,discharge)<0 or not 0<ec<=1 or not 0<ed<=1:
        raise ValueError("invalid storage inputs")
    bins=(cap-res)//unit
    if bins>1024:raise ValueError("energy grid exceeds 1024 usable bins")
    raw=spec["edges"]; start=spec["start"]
    if not isinstance(raw,list) or not 1<=len(raw)<=32:
        raise ValueError("expected one to 32 graph edges")
    graph=[]; duration=None; seen=set(); supplied=set(); covered=set(); totalsteps=0
    for edge in raw:
        if not isinstance(edge,dict) or set(edge)!={"id","from","to","segments"}:
            raise ValueError("unexpected edge fields")
        name,source,target,rows=(edge[x] for x in ("id","from","to","segments"))
        if any(type(v) is not str or not re.fullmatch(r"[A-Za-z0-9_-]{1,32}",v) for v in (name,source,target)) or name in seen:
            raise ValueError("invalid or duplicate edge identifier")
        seen.add(name);supplied.add(source);covered.update((source,target))
        if not isinstance(rows,list) or not 1<=len(rows)<=32:
            raise ValueError("invalid profile length")
        segments=[]
        for row in rows:
            if not isinstance(row,list) or len(row)!=3:
                raise ValueError("expected duration, generation and retention")
            t,g,a=map(q,row)
            if t<=0 or g<0 or not 0<a<=1:
                raise ValueError("invalid segment values")
            segments.append((t,g,a))
        length=sum(x[0] for x in segments)
        if duration is not None and length!=duration:raise ValueError("all edge profiles must have equal duration")
        duration=length
        totalsteps+=len(segments)
        graph.append((name,source,target,segments))
    if type(start) is not str or start not in covered or supplied!=covered or len(covered)>16 or totalsteps*(bins+1)>60_000:
        raise ValueError("unknown start, terminal node or excessive graph cost")
    def trial(mw):
        bounds,maps,n=invariant([(a,b,apply_load(s,F(mw,1000),charge,discharge,ec,ed)) for _,a,b,s in graph],bins,unit)
        verdict={"feasible":bounds[start]<=bins,"rounds":n,
                 "minimum_usable_j":{k:str(v*unit) if v<=bins else None for k,v in bounds.items()}}
        if verdict["feasible"]:
            verdict["edge_witnesses"]={}
            for (label,a,b,_),(_,_,mapped) in zip(graph,maps):
                if bounds[a]<=bins:
                    ending=mapped[bounds[a]]
                    if ending<bounds[b]:raise ArithmeticError("invalid invariant witness")
                    verdict["edge_witnesses"][label]={"starting_j":str(bounds[a]*unit),"ending_j":str(ending*unit)}
        return verdict
    lo,hi=0,int(max(g for _,_,_,rows in graph for _,g,_ in rows)*1000)+1
    while hi-lo>1:
        mid=(lo+hi)//2
        if trial(mid)["feasible"]:lo=mid
        else:hi=mid
    return {"maximum_load_mw":lo,"maximum":trial(lo),"next_load_mw":lo+1,"next":trial(lo+1),
            "energy_step_j":str(unit),"effective_usable_capacity_j":str(bins*unit)}

def main():
    try:
        if len(sys.argv)!=2:raise ValueError("provide JSON path")
        with Path(sys.argv[1]).open("rb") as f: data=f.read(65537)
        if len(data)>65536:raise ValueError("input exceeds 64 KiB")
        print(json.dumps(solve(json.loads(data)),indent=2))
        return 0
    except (ValueError,OSError,RecursionError) as e:
        print(f"orbitgraphreserve: {e}",file=sys.stderr)
        return 2
if __name__=="__main__":raise SystemExit(main())
