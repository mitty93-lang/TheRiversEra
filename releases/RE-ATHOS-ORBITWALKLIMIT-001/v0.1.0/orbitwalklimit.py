"""Exact sustained load for a lossless, finite-capacity transition graph."""
from fractions import Fraction as F
import json
from pathlib import Path
import re
import sys


def q(value):
    if type(value) not in (int, str) or not re.fullmatch(r"[0-9]{1,7}(?:/[1-9][0-9]{0,5}|\.[0-9]{1,6})?", str(value)):
        raise ValueError("expected a bounded nonnegative rational")
    return F(value)


def solve(inp):
    if not isinstance(inp, dict) or set(inp) != {"capacity","start","node_count","edges"}:
        raise ValueError("expected capacity, start, node_count and edges")
    n=inp["node_count"]; start=inp["start"]; raw=inp["edges"]; capacity=q(inp["capacity"])
    if type(n) is not int or not 1<=n<=8 or type(start) is not int or not 0<=start<n:
        raise ValueError("invalid graph size or start")
    if not isinstance(raw,list) or len(raw)>32:
        raise ValueError("edge count exceeds limit")
    graph=[[] for _ in range(n)]
    for i,row in enumerate(raw):
        if not isinstance(row,list) or len(row)!=4:
            raise ValueError("edge must be [from,to,duration,generated_energy]")
        a,b,t,e=row
        if type(a) is not int or type(b) is not int or not 0<=a<n or not 0<=b<n:
            raise ValueError("invalid edge endpoint")
        t,e=q(t),q(e)
        if t<=0:
            raise ValueError("duration must be positive")
        graph[a].append((b,t,e,i))
    seen={start}; todo=[start]
    while todo:
        u=todo.pop()
        for v,_,_,_ in graph[u]:
            if v not in seen:
                seen.add(v);todo.append(v)

    best_path=best_cycle=None; paths=cycles=visits=0
    def visit(origin,v,used,edges,t,e):
        nonlocal best_path,best_cycle,paths,cycles,visits
        for to,dt,de,index in graph[v]:
            visits+=1
            if visits>250000:
                raise ValueError("path enumeration budget exceeded")
            seq=edges+(index,); tt=t+dt; ee=e+de
            if to==origin:
                # Count each cycle once at its minimum vertex.
                if origin==min(used):
                    cycles+=1
                    p=(ee/tt,seq,tt,ee)
                    best_cycle=p if best_cycle is None else min(p,best_cycle)
            elif to not in used:
                paths+=1
                p=((capacity+ee)/tt,seq,tt,ee)
                best_path=p if best_path is None else min(p,best_path)
                visit(origin,to,used|{to},seq,tt,ee)

    for origin in sorted(seen):visit(origin,origin,{origin},(),F(0),F(0))
    candidates=[(x[0],kind) for kind,x in (("simple_path",best_path),("simple_cycle",best_cycle)) if x is not None]
    def show(x):
        return None if x is None else {"load":str(x[0]),"edge_indices":list(x[1]),"duration":str(x[2]),"generated_energy":str(x[3])}
    lim=min((x[0] for x in candidates),default=None)
    return {"maximum_sustainable_load":None if lim is None else str(lim),
            "binding_constraints":[k for v,k in candidates if v==lim],
            "path_bound":show(best_path),"cycle_bound":show(best_cycle),
            "reachable_nodes":len(seen),"simple_paths_checked":paths,"simple_cycles_checked":cycles}


def main():
    try:
        if len(sys.argv)!=2: raise ValueError("provide JSON path")
        with Path(sys.argv[1]).open("rb") as f:
            raw=f.read(8193)
        if len(raw)>8192:raise ValueError("input exceeds 8 KiB")
        print(json.dumps(solve(json.loads(raw)),indent=2))
        return 0
    except (ValueError,OSError,RecursionError) as err:
        print(f"orbitwalklimit: {err}",file=sys.stderr)
        return 2
if __name__=="__main__":raise SystemExit(main())
