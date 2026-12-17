"""Exact precision under a marked missing source plus an unmarked wrong source."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from quantized_probe import coefficient

def solve(probes,target,coarse_step,ratio,origin,costs,groups,losses):
    ts=tuple(map(F,probes));t,q,p=map(F,(target,coarse_step,origin));n=len(ts)
    if not 3<=n<=7 or not F(1,16)<=q<=1 or not 0<=p<q or type(ratio)is not int or not 2<=ratio<=4:raise ValueError('invalid precision or probe dimensions')
    if len(costs)!=n or any(type(c)is not int or not 1<=c<=20 for c in costs):raise ValueError('invalid costs')
    if not 1<=len(groups)<=n or any(not 1<=len(g)<=n or any(type(i)is not int or not 0<=i<n for i in g) for g in groups) or sorted(i for g in groups for i in g)!=list(range(n)):raise ValueError("groups must partition all readings")
    if type(losses)is not int or losses not in [0,1]:raise ValueError("marked loss budget must be 0 or 1")
    owner=[next(j for j,g in enumerate(groups) if i in g) for i in range(n)]
    spread=[]
    for m in range(1<<n):
        spread.append(len({owner[i] for i in range(n) if m>>i&1}))
    compatibility=[c<=2+losses for c in spread]
    fine=q/ratio; lines=[coefficient(x,'tail') for x in ts]
    cuts={-F(1),F(1)}
    for a,b in lines:
        if b:
            for k in range((a-abs(b)-p)//fine,(a+abs(b)-p)//fine+1):
                x=(p+k*fine-a)/b
                if -1<x<1:cuts.add(x)
    cuts=sorted(cuts)
    def bins(x):return tuple((a+b*x-p)//fine for a,b in lines)
    spans=[(bins(x),x,x) for x in cuts]+[(bins((x+y)/2),x,y) for x,y in zip(cuts,cuts[1:])]
    records={}
    for (u,a,_),(v,_,b) in product(spans,repeat=2):
        coarse=sum(1<<i for i,(x,y) in enumerate(zip(u,v)) if x//ratio!=y//ratio)
        if not compatibility[coarse]:continue
        extra=sum(1<<i for i,(x,y) in enumerate(zip(u,v)) if x!=y and x//ratio==y//ratio)
        records[coarse,extra]=max(b-a,records.get((coarse,extra),-F(3)))
    target_slope=abs(coefficient(t,'excess')[1])
    all_choices=[]
    for m in range(1<<n):
        I=[i for i in range(n) if m>>i&1]
        w=target_slope*max(y for (c,x),y in records.items() if compatibility[c|(x&m)])
        all_choices.append((sum(costs[i] for i in I),w,I))
    best=None;front=[]
    for a in sorted({c for c,_,_ in all_choices}):
        w=min(w for c,w,_ in all_choices if c<=a)
        if best is None or w<best:
            front.append(dict(budget=a,width=str(w),cheapest_masks=[I for c,v,I in all_choices if c==a and v==w]));best=w
    return dict(frontier=front,slot_index_base=0)

if __name__=='__main__':
    try:
        with open(sys.argv[1],'rb') as f:d=json.loads(f.read(16385))
        if set(d)!={'probes','target','coarse_step','ratio','origin','costs','groups','losses'}:raise ValueError('unexpected fields')
        print(json.dumps(solve(**d),indent=2,sort_keys=True))
    except (ValueError,TypeError,IndexError,KeyError,OSError,ZeroDivisionError) as e:raise SystemExit(str(e))
