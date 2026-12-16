"""Exact minimum usable lossless storage at fixed load on a transition graph."""
from fractions import Fraction as F
import json
from pathlib import Path
import re
import sys


def q(x):
    if type(x) not in (int,str) or not re.fullmatch(r"[0-9]{1,7}(?:/[1-9][0-9]{0,5}|\.[0-9]{1,6})?",str(x)):
        raise ValueError("expected nonnegative bounded rational")
    return F(x)


def solve(inp):
    if not isinstance(inp,dict) or set(inp)!={"load","start","node_count","edges"}:
        raise ValueError("expected load, start, node_count and edges")
    n=inp["node_count"]; start=inp["start"]; load=q(inp["load"]); src=inp["edges"]
    if type(n) is not int or not 1<=n<=64 or type(start) is not int or not 0<=start<n:
        raise ValueError("invalid graph size or start")
    if not isinstance(src,list) or len(src)>1024:
        raise ValueError("edge count exceeds limit")
    out=[[] for _ in range(n)]; edges=[]
    for i,r in enumerate(src):
        if not isinstance(r,list) or len(r)!=4:raise ValueError("edge requires [from,to,duration,generated_energy]")
        a,b,t,g=r
        if type(a) is not int or type(b) is not int or not 0<=a<n or not 0<=b<n:
            raise ValueError("invalid edge endpoint")
        t,g=q(t),q(g)
        if t==0:raise ValueError("duration must be positive")
        w=t*load-g
        out[a].append(b); edges.append((a,b,w,i))
    reached={start}; pending=[start]
    while pending:
        for v in out[pending.pop()]:
            if v not in reached:
                reached.add(v);pending.append(v)
    edges=[row for row in edges if row[0] in reached]
    byindex={row[3]:row for row in edges}
    best={i:(F(0),()) for i in reached}
    improved=set()
    for iteration in range(1,len(reached)+1):
        nextbest=best.copy(); improved=set()
        for a,b,w,i in edges:
            score,prev=best[a]
            if score+w>nextbest[b][0]:
                nextbest[b]=(score+w,prev+(i,))
                improved.add(b)
        best=nextbest
        if not improved:
            break
    if improved and iteration==len(reached):
        seq=best[min(improved)][1]
        origin=byindex[seq[0]][0]
        v=origin; total=F(0); prefix={origin:[(0,total)]}
        for pos,i in enumerate(seq,1):
            a,v,w,_=byindex[i];total+=w
            for at,old in prefix.get(v,()):
                if total>old:
                    return {"reachable_nodes":len(reached),"relaxation_passes":iteration,
                            "minimum_usable_capacity":None,"critical_walk":None,
                            "draining_cycle":{"edge_indices":list(seq[at:pos]),"deficit":str(total-old)}}
            prefix.setdefault(v,[]).append((pos,total))
        raise RuntimeError("internal cycle witness invariant failed")
    amount,walk=min(best.values(),key=lambda x:(-x[0],len(x[1]),x[1]))
    return {"reachable_nodes":len(reached),"relaxation_passes":iteration,
            "minimum_usable_capacity":str(amount),"critical_walk":list(walk),"draining_cycle":None}


def main():
    try:
        if len(sys.argv)!=2:raise ValueError("provide JSON path")
        with Path(sys.argv[1]).open("rb") as f:data=f.read(65537)
        if len(data)>65536:raise ValueError("input exceeds 64 KiB")
        print(json.dumps(solve(json.loads(data)),indent=2))
        return 0
    except (ValueError,OSError,RecursionError) as e:
        print(f"orbitcapacityexact: {e}",file=sys.stderr);return 2
if __name__=="__main__":raise SystemExit(main())
