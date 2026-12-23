"""Exact lexicographic rank/unrank for fixed-size subsets with color quota intervals."""
import argparse,json,math,sys
from pathlib import Path
from functools import lru_cache
def solve(d):
    if type(d)is not dict or set(d) not in ({"colors","bounds","k","rank"},{"colors","bounds","k","subset"}):raise ValueError("colors, bounds, k and rank or subset required")
    c,b,k=d["colors"],d["bounds"],d["k"]
    if type(c)is not list or len(c)>512 or type(b)is not list or not 1<=len(b)<=32 or type(k)is not int or not 0<=k<=len(c):raise ValueError("size limit")
    n=len(c);g=len(b)
    if any(type(x)is not int or not 0<=x<g for x in c):raise ValueError("invalid color")
    for v in b:
        if type(v)is not list or len(v)!=2 or any(type(x)is not int for x in v) or not 0<=v[0]<=v[1]<=n:raise ValueError("invalid bounds")
    suf=[[0]*g for _ in range(n+1)]
    for i in range(n-1,-1,-1):suf[i]=suf[i+1].copy();suf[i][c[i]]+=1
    work=0
    @lru_cache(maxsize=4096)
    def count(start,chosen):
        nonlocal work
        left=k-sum(chosen)
        if not 0<=left<=n-start:return 0
        spans=[(max(0,lo-u),min(hi-u,a,left)) for (lo,hi),u,a in zip(b,chosen,suf[start])]
        if any(lo>hi for lo,hi in spans) or sum(lo for lo,hi in spans)>left or sum(hi for lo,hi in spans)<left:return 0
        # Coefficient extraction from product of truncated binomial generating functions.
        dp={0:1}
        for (lo,hi),a in zip(spans,suf[start]):
            nd={}
            for j,w in dp.items():
                for v in range(lo,min(hi,left-j)+1):
                    work+=1
                    if work>3_000_000:raise ValueError("interval counting workload limit")
                    nd[j+v]=nd.get(j+v,0)+w*math.comb(a,v)
            dp=nd
        return dp.get(left,0)
    used=[0]*g;total=count(0,tuple(used));start=0;rank=0
    if not total:raise ValueError("infeasible quota intervals")
    if "subset" in d:
        s=d["subset"]
        if type(s)is not list or len(s)!=k or any(type(v)is not int or not 0<=v<n for v in s) or any(a>=z for a,z in zip(s,s[1:])):raise ValueError("invalid subset")
        for v in s:
            for i in range(start,v):
                used[c[i]]+=1;rank+=count(i+1,tuple(used));used[c[i]]-=1
            used[c[v]]+=1;start=v+1
        if not all(lo<=u<=hi for u,(lo,hi) in zip(used,b)):raise ValueError("subset violates quota intervals")
    else:
        rank=d["rank"]
        if type(rank)is not int or not 0<=rank<total:raise ValueError("rank out of range")
        rem=rank;s=[]
        for _ in range(k):
            for i in range(start,n):
                used[c[i]]+=1;w=count(i+1,tuple(used))
                if rem<w:s.append(i);start=i+1;break
                rem-=w;used[c[i]]-=1
            else:raise ArithmeticError("unranking inconsistency")
        if rem or not all(lo<=u<=hi for u,(lo,hi) in zip(used,b)):raise ArithmeticError("unranking remainder")
    return {"schema":"athos.combindex-interval.v1","count":total,"rank":rank,"subset":s,"realized_counts":used}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("worksheet",type=Path);a=p.parse_args()
    try:
        with a.worksheet.open("rb") as f:data=f.read(100001)
        if len(data)>100000:raise ValueError("oversize")
        print(json.dumps(solve(json.loads(data)),sort_keys=True,indent=2));return 0
    except (ValueError,OSError,TypeError,KeyError,ArithmeticError,RecursionError) as e:p.exit(2,str(e)+"\n")
if __name__=="__main__":sys.exit(main())
