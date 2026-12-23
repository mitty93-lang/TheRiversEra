"""Exact lexicographic rank of subsets with prescribed disjoint color quotas."""
import argparse,json,math,sys
from pathlib import Path
def solve(d):
    if type(d)is not dict or set(d) not in ({"colors","quotas","subset"},{"colors","quotas","rank"}):raise ValueError("colors, quotas and subset or rank required")
    c,q=d["colors"],d["quotas"]
    if type(c)is not list or len(c)>512 or type(q)is not list or not 1<=len(q)<=32:raise ValueError("size limit")
    if any(type(x)is not int or not 0<=x<len(q) for x in c) or any(type(x)is not int or not 0<=x<=len(c) for x in q):raise ValueError("invalid color or quota")
    n=len(c);suffix=[[0]*len(q) for _ in range(n+1)]
    for i in range(n-1,-1,-1):suffix[i]=suffix[i+1].copy();suffix[i][c[i]]+=1
    def count(start,needs):
        if any(v<0 or v>available for v,available in zip(needs,suffix[start])):return 0
        return math.prod(math.comb(a,v) for a,v in zip(suffix[start],needs))
    total=count(0,q)
    if not total:raise ValueError("infeasible quotas")
    needs=q.copy();start=0;k=sum(q);rank=0
    if "subset" in d:
        s=d["subset"]
        if type(s)is not list or len(s)!=k or any(type(x)is not int or not 0<=x<n for x in s) or any(a>=b for a,b in zip(s,s[1:])):raise ValueError("invalid subset")
        for v in s:
            for i in range(start,v):
                needs[c[i]]-=1;rank+=count(i+1,needs);needs[c[i]]+=1
            if needs[c[v]]<=0:raise ValueError("subset quota mismatch")
            needs[c[v]]-=1;start=v+1
        if any(needs):raise ValueError("subset quota mismatch")
    else:
        rank=d["rank"]
        if type(rank)is not int or not 0<=rank<total:raise ValueError("rank out of range")
        residual=rank;s=[]
        for _ in range(k):
            for i in range(start,n):
                needs[c[i]]-=1;w=count(i+1,needs)
                if residual<w:s.append(i);start=i+1;break
                residual-=w;needs[c[i]]+=1
            else:raise ArithmeticError("inconsistent unranking")
        if residual or any(needs):raise ArithmeticError("inconsistent remainder")
    return {"schema":"athos.combindex-quota.v1","count":total,"rank":rank,"subset":s,"quotas":q}
def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("worksheet",type=Path);z=ap.parse_args()
    try:
        with z.worksheet.open("rb") as f:b=f.read(100001)
        if len(b)>100000:raise ValueError("input too large")
        print(json.dumps(solve(json.loads(b)),sort_keys=True,indent=2));return 0
    except (OSError,ValueError,KeyError,TypeError,RecursionError,ArithmeticError) as e:ap.exit(2,str(e)+"\n")
if __name__=="__main__":sys.exit(main())
