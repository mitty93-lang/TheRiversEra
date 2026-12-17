"""Minimum integer transfer limit for two synthetic cyclic energy stores."""
from itertools import product
import json,sys
def solve(cap,rows):
    if len(cap)!=2 or any(type(c)is not int or not 0<=c<=6 for c in cap) or not 1<=len(rows)<=16:raise ValueError("invalid storage dimensions")
    if any(len(row)!=4 or any(type(x)is not int or not 0<=x<=20 for x in row) for row in rows):raise ValueError("invalid energy inputs")
    S=list(product(*(range(c+1) for c in cap)));layers=[]
    for da,ga,db,gb in rows:
        layer={}
        for s,r in S:
            exits=[]
            for t,u in S:
                low=max(s-da-t,u-r+db-gb);high=min(s+ga-da-t,u-r+db)
                if low<=high:
                    q=min(high,max(low,0))
                    exits.append(((t,u),q))
            layer[s,r]=exits
        layers.append(layer)
    best=None
    for init in S:
        dp={init:(0,())}
        for layer in layers:
            next={}
            for s,(cost,path) in dp.items():
                for t,q in layer[s]:
                    x=(max(cost,abs(q)),path+((s,t,q),))
                    if t not in next or x<next[t]:next[t]=x
            dp=next
        if init in dp and (best is None or dp[init]<best):best=dp[init]
    return dict(minimum_peak_transfer=best[0],witness=best[1]) if best else dict(minimum_peak_transfer=None,witness=None)
if __name__=="__main__":
    try:
        with open(sys.argv[1],encoding="utf-8") as f:d=json.loads(f.read(16385))
        if set(d)!={"cap","rows"}:raise ValueError("unexpected fields")
        print(json.dumps(solve(**d),sort_keys=True))
    except (ValueError,TypeError,KeyError,IndexError,OSError) as e:raise SystemExit(str(e))
