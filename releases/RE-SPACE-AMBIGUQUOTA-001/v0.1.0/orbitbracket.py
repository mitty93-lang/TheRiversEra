"""Directed orbital-profile reserve: lower and upper certificates for the exact model."""
from bisect import bisect_left, bisect_right
from fractions import Fraction as F
from pathlib import Path
import json
import re
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from retainbuffer import apply_load,q


def edge_map(rows, grid, upward):
    if rows is None:
        return [-1]*len(grid)
    capacity=grid[-1]
    ends=[]
    for start in grid:
        e=start
        for retain,delta in rows:
            nxt=retain*e+delta
            if nxt<0:
                e=None
                break
            nxt=min(capacity,nxt)
            i=(bisect_left(grid,nxt) if upward else bisect_right(grid,nxt)-1)
            e=grid[i]
        ends.append(-1 if e is None else bisect_left(grid,e))
    if any(a>b for a,b in zip(ends,ends[1:])):
        raise ArithmeticError("nonmonotone interval")
    return ends


def certificate(edges, grid, upward, start):
    top=len(grid)
    nodes=sorted({v for _,src,dst,_ in edges for v in (src,dst)})
    compiled=[(name,a,b,edge_map(rows,grid,upward)) for name,a,b,rows in edges]
    bounds=dict.fromkeys(nodes,0)
    for rounds in range(1,len(nodes)*top+2):
        new=dict.fromkeys(nodes,0)
        for _,a,b,m in compiled:
            new[a]=max(new[a],top if bounds[b]==top else bisect_left(m,bounds[b]))
        if new==bounds:
            break
        if any(new[k]<bounds[k] for k in nodes):
            raise ArithmeticError("nonmonotone viability bound")
        bounds=new
    else:
        raise ArithmeticError("finite state iteration did not converge")
    res={"feasible":bounds[start]<top,"rounds":rounds,
         "least_energy_j":{k:str(grid[i]) if i<top else None for k,i in bounds.items()}}
    if not upward and res["feasible"]:
        edges={}
        for label,a,b,m in compiled:
            if bounds[a]<top:
                x,y=bounds[a],m[bounds[a]]
                if y<bounds[b]:
                    raise ArithmeticError("invalid edge witness")
                edges[label]={"start_j":str(grid[x]),"end_floor_j":str(grid[y])}
        res["edge_witnesses"]=edges
    return res


def solve(spec):
    if not isinstance(spec,dict) or set(spec)!={"edges","start","energy_step_j","capacity_j","reserve_j","charge_w","discharge_w","eta_charge","eta_discharge"}:
        raise ValueError("unexpected input fields")
    unit,cap,res,charge,discharge,ec,ed=(q(spec[k]) for k in ("energy_step_j","capacity_j","reserve_j","charge_w","discharge_w","eta_charge","eta_discharge"))
    if unit<=0 or not 0<=res<=cap or min(charge,discharge)<0 or not 0<ec<=1 or not 0<ed<=1:
        raise ValueError("invalid storage inputs")
    capacity=cap-res
    bins=capacity//unit
    top=bins+(capacity!=unit*bins)
    if top>1024:raise ValueError("energy grid exceeds 1024 usable intervals")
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
    if type(start) is not str or start not in covered or supplied!=covered or len(covered)>16 or totalsteps*(top+1)>60_000:
        raise ValueError("unknown start, terminal node or excessive graph cost")
    grid=[i*unit for i in range(bins+1)]
    if grid[-1]!=capacity:
        grid.append(capacity)
    generation_cap=max(g for _,_,_,rows in graph for _,g,_ in rows)
    cap_mw=generation_cap*1000//1
    def check(mw, upward):
        edges=[(name,a,b,apply_load(s,F(mw,1000),charge,discharge,ec,ed)) for name,a,b,s in graph]
        return certificate(edges,grid,upward,start)
    def last(upward, floor=0):
        lo,hi=floor,cap_mw+1
        while hi-lo>1:
            mid=(lo+hi)//2
            if check(mid,upward)["feasible"]:
                lo=mid
            else:
                hi=mid
        return lo
    lower=last(False)
    upper=last(True,lower)
    l=check(lower,False)
    u=check(upper+1,True)
    status=("certified_exact" if lower==upper else "certified_interval")
    if not l["feasible"]:
        raise ArithmeticError("invalid lower load certificate")
    if u["feasible"]:
        # Above every segment's generation, even a full exact store depletes.
        # An optimistic ceiling can create a false steady state there.
        if upper!=cap_mw:
            raise ArithmeticError("invalid upper load certificate")
        u={"feasible":False,"reason":"above_all_segment_generation"}
    return {"status":status,"lower_mw":lower,"upper_mw":upper,"gap_mw":upper-lower,
            "energy_step_j":str(unit),"usable_capacity_j":str(capacity),"grid_states":len(grid),
            "lower_witness":l,"first_impossible_mw":upper+1,"upper_exclusion":u}


def main():
    try:
        if len(sys.argv)!=2:raise ValueError("provide JSON path")
        with Path(sys.argv[1]).open("rb") as f: data=f.read(65537)
        if len(data)>65536:raise ValueError("input exceeds 64 KiB")
        print(json.dumps(solve(json.loads(data)),indent=2))
        return 0
    except (ValueError,OSError,RecursionError) as e:
        print(f"orbitbracket: {e}",file=sys.stderr)
        return 2

if __name__=="__main__":raise SystemExit(main())
