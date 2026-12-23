"""Rank/unrank color-quota subsets with required and prohibited indices."""
import argparse,json,sys
from pathlib import Path
from interval_index import solve as ranker

def solve(d):
    keys={"colors","bounds","k","required","excluded"}
    if type(d)is not dict or set(d) not in (keys|{"rank"},keys|{"subset"}):raise ValueError("invalid worksheet fields")
    c,b,k=d["colors"],d["bounds"],d["k"]
    if type(c)is not list or len(c)>512 or type(b)is not list or not 1<=len(b)<=32 or type(k)is not int or not 0<=k<=len(c):raise ValueError("size limit")
    n,g=len(c),len(b)
    if any(type(x)is not int or not 0<=x<g for x in c):raise ValueError("invalid color")
    for q in b:
        if type(q)is not list or len(q)!=2 or any(type(x)is not int for x in q) or not 0<=q[0]<=q[1]<=n:raise ValueError("invalid bounds")
    def indexset(v):
        if type(v)is not list or any(type(x)is not int or not 0<=x<n for x in v) or len(set(v))!=len(v):raise ValueError("invalid index set")
        return set(v)
    required,excluded=indexset(d["required"]),indexset(d["excluded"])
    if required&excluded:raise ValueError("conflicting fixed positions")
    free=[i for i in range(n) if i not in required|excluded]
    if not 0<=k-len(required)<=len(free):raise ValueError("infeasible fixed positions")
    fixed_counts=[sum(c[i]==j for i in required) for j in range(g)]
    free_counts=[sum(c[i]==j for i in free) for j in range(g)]
    bounds=[]
    for (lo,hi),used,avail in zip(b,fixed_counts,free_counts):
        a,z=max(0,lo-used),min(hi-used,avail)
        if a>z:raise ValueError("fixed positions violate color quota")
        bounds.append([a,z])
    reduced={"colors":[c[i] for i in free],"bounds":bounds,"k":k-len(required)}
    if "subset" in d:
        s=d["subset"];vs=indexset(s)
        if len(s)!=k or s!=sorted(s) or not required<=vs or vs&excluded:raise ValueError("subset violates fixed positions")
        lookup={v:i for i,v in enumerate(free)}
        reduced["subset"]=[lookup[v] for v in s if v not in required]
    else:reduced["rank"]=d["rank"]
    r=ranker(reduced);chosen=sorted(required|{free[i] for i in r["subset"]})
    return {"schema":"athos.combindex-conditioned.v1","count":r["count"],"rank":r["rank"],"subset":chosen,"realized_counts":[sum(c[i]==j for i in chosen) for j in range(g)]}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("worksheet",type=Path);a=p.parse_args()
    try:
      with a.worksheet.open("rb") as f:b=f.read(100001)
      if len(b)>100000:raise ValueError("oversize")
      print(json.dumps(solve(json.loads(b)),sort_keys=True,indent=2));return 0
    except (OSError,ValueError,KeyError,TypeError,ArithmeticError,RecursionError) as e:p.exit(2,str(e)+"\n")
if __name__=="__main__":raise SystemExit(main())
