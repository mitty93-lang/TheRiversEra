"""Rank and unrank subsets in lexicographic order without listing all subsets."""
import argparse,json,math,sys
from pathlib import Path
def solve(x):
    if type(x) is not dict or set(x) not in ({"n","k","subset"},{"n","k","rank"}):
        raise ValueError("provide n, k and exactly one of subset or rank")
    n,k=x["n"],x["k"]
    if type(n) is not int or type(k) is not int or not 0<=k<=n<=512:
        raise ValueError("expected 0 <= k <= n <= 512")
    total=math.comb(n,k)
    def block(start,pick,left):
        # Count subsets whose next entry lies in [start,pick).
        return math.comb(n-start,left)-math.comb(n-pick,left)
    if "subset" in x:
        s=x["subset"]
        if type(s) is not list or len(s)!=k or any(type(a) is not int or not 0<=a<n for a in s) or any(a>=b for a,b in zip(s,s[1:])):
            raise ValueError("subset needs k distinct increasing 0-based integers")
        rank=0; start=0
        for i,p in enumerate(s):
            rank+=block(start,p,k-i);start=p+1
    else:
        rank=x["rank"]
        if type(rank) is not int or not 0<=rank<total:
            raise ValueError("rank out of range")
        residue=rank; s=[];start=0
        for left in range(k,0,-1):
            lo,hi=start,n-left
            while lo<hi:
                mid=(lo+hi+1)//2
                if block(start,mid,left)<=residue:lo=mid
                else:hi=mid-1
            residue-=block(start,lo,left);s.append(lo);start=lo+1
    return {"n":n,"k":k,"count":total,"rank":rank,"subset":s}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("input",type=Path);a=p.parse_args()
    try:
        with a.input.open("rb") as f:b=f.read(16385)
        if len(b)>16384:raise ValueError("input exceeds 16 KiB")
        print(json.dumps(solve(json.loads(b)),indent=2));return 0
    except (OSError,ValueError,RecursionError) as e:
        print(str(e),file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
