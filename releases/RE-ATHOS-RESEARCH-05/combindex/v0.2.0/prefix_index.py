"""Exact lexicographic rank interval for a prefix of a color-quota subset."""
import argparse,json,math,sys
from pathlib import Path
from functools import lru_cache

def solve(d):
    if type(d)is not dict or set(d)!={"colors","bounds","k","prefix"}:raise ValueError("colors, bounds, k, prefix required")
    c,b,k,p=d["colors"],d["bounds"],d["k"],d["prefix"]
    if type(c)is not list or len(c)>512 or type(b)is not list or not 1<=len(b)<=32 or type(k)is not int or not 0<=k<=len(c):raise ValueError("size limit")
    n,g=len(c),len(b)
    if any(type(x)is not int or not 0<=x<g for x in c):raise ValueError("invalid color")
    if type(p)is not list or len(p)>k or any(type(x)is not int or not 0<=x<n for x in p) or any(x>=y for x,y in zip(p,p[1:])):raise ValueError("invalid prefix")
    for v in b:
        if type(v)is not list or len(v)!=2 or any(type(x)is not int for x in v) or not 0<=v[0]<=v[1]<=n:raise ValueError("invalid bounds")
    suf=[[0]*g for _ in range(n+1)]
    for i in range(n-1,-1,-1):suf[i]=suf[i+1].copy();suf[i][c[i]]+=1
    work=0
    @lru_cache(maxsize=4096)
    def count(start,used):
        nonlocal work
        left=k-sum(used)
        if not 0<=left<=n-start:return 0
        spans=[(max(0,lo-u),min(hi-u,a,left)) for (lo,hi),u,a in zip(b,used,suf[start])]
        if any(lo>hi for lo,hi in spans) or sum(lo for lo,hi in spans)>left or sum(hi for lo,hi in spans)<left:return 0
        dp={0:1}
        for (lo,hi),a in zip(spans,suf[start]):
            nd={}
            for j,w in dp.items():
                for v in range(lo,min(hi,left-j)+1):
                    work+=1
                    if work>3_000_000:raise ValueError("coefficient workload limit")
                    nd[j+v]=nd.get(j+v,0)+w*math.comb(a,v)
            dp=nd
        return dp.get(left,0)
    used=[0]*g;start=0;lower=0;total=count(0,tuple(used))
    for v in p:
        for i in range(start,v):
            used[c[i]]+=1;lower+=count(i+1,tuple(used));used[c[i]]-=1
        used[c[v]]+=1;start=v+1
    size=count(start,tuple(used))
    if lower+size>total:raise ArithmeticError("interval inconsistent")
    return {"schema":"athos.combindex-prefix.v1","prefix":p,"total_count":total,"start_rank":lower,"stop_rank":lower+size,"prefix_count":size}

def main():
    a=argparse.ArgumentParser(description=__doc__);a.add_argument("worksheet",type=Path);z=a.parse_args()
    try:
      with z.worksheet.open("rb") as f:raw=f.read(100001)
      if len(raw)>100000:raise ValueError("oversize")
      print(json.dumps(solve(json.loads(raw)),sort_keys=True,indent=2));return 0
    except (OSError,ValueError,TypeError,KeyError,ArithmeticError,RecursionError) as e:a.exit(2,str(e)+"\n")
if __name__=="__main__":raise SystemExit(main())
