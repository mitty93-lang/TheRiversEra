"""Exact comparison of prepaid versus availability-adaptive precision."""
from fractions import Fraction as F
from pathlib import Path
from itertools import product
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from quantized_probe import coefficient

def solve(probes,target,coarse_step,ratio,origin,costs,groups):
    ts=tuple(map(F,probes));t,q,p=map(F,(target,coarse_step,origin));n=len(ts)
    if not 3<=n<=7 or not F(1,16)<=q<=1 or not 0<=p<q or type(ratio)is not int or not 2<=ratio<=4:raise ValueError("invalid geometry")
    if len(costs)!=n or any(type(c)is not int or not 1<=c<=20 for c in costs):raise ValueError("invalid costs")
    if not 1<=len(groups)<=n or any(not g or any(type(i)is not int or not 0<=i<n for i in g) for g in groups) or sorted(i for g in groups for i in g)!=list(range(n)):raise ValueError("groups must partition slots")
    own=[next(j for j,g in enumerate(groups) if i in g) for i in range(n)]
    miss=[0]+[sum(1<<i for i in g) for g in groups]
    spread=[len({own[i] for i in range(n) if m>>i&1}) for m in range(1<<n)]
    coeff=[coefficient(x,'tail') for x in ts];fine=q/ratio
    cuts={-F(1),F(1)}
    for a,b in coeff:
        if b:
            for k in range((a-abs(b)-p)//fine,(a+abs(b)-p)//fine+1):
                x=(p+k*fine-a)/b
                if -1<x<1:cuts.add(x)
    cuts=sorted(cuts)
    def word(x):return tuple((a+b*x-p)//fine for a,b in coeff)
    cells=[(word(x),x,x) for x in cuts]+[(word((x+y)/2),x,y) for x,y in zip(cuts,cuts[1:])]
    data={}
    for (u,a,_),(v,_,b) in product(cells,repeat=2):
        c=sum(1<<i for i,(x,y) in enumerate(zip(u,v)) if x//ratio!=y//ratio)
        r=sum(1<<i for i,(x,y) in enumerate(zip(u,v)) if x!=y and x//ratio==y//ratio)
        data[c,r]=max(b-a,data.get((c,r),-F(3)))
    E=abs(coefficient(t,'excess')[1])
    slots=[tuple(i for i in range(n) if m>>i&1) for m in range(1<<n)]
    prices=[sum(costs[i] for i in A) for A in slots]
    widths=[[E*max(d for (c,r),d in data.items() if spread[(c|(r&m))&~lost]<=2)
            for m in range(1<<n)] for lost in miss]
    out=[];prev=None
    for b in sorted(set(prices)):
        feasible=[m for m,c in enumerate(prices) if c<=b]
        pre=min(max(w[m] for w in widths) for m in feasible)
        local_choices=[min((w[m],prices[m],m) for m in feasible if not m&loss) for w,loss in zip(widths,miss)]
        post=max(w for w,_,_ in local_choices)
        if prev!=(pre,post):
            pre_mask=min((prices[m],m) for m in feasible if max(w[m] for w in widths)==pre)[1]
            out.append(dict(budget=b,prepaid_width=str(pre),adaptive_width=str(post),prepaid_mask=list(slots[pre_mask]),
                            adaptive_by_erasure=[dict(missing_source=j-1,fine_slots=list(slots[m]),paid=c,width=str(w)) for j,(w,c,m) in enumerate(local_choices)]))
            prev=pre,post
    return dict(frontier=out,slot_index_base=0)

if __name__=='__main__':
    try:
        with open(sys.argv[1],'rb') as f:d=json.loads(f.read(16385))
        if set(d)!={'probes','target','coarse_step','ratio','origin','costs','groups'}:raise ValueError("unexpected fields")
        print(json.dumps(solve(**d),indent=2,sort_keys=True))
    except (ValueError,TypeError,IndexError,KeyError,OSError,ZeroDivisionError) as e:raise SystemExit(str(e))
