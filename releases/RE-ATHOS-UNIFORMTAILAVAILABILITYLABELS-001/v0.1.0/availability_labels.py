"""Value of coarse availability labels for an exact precision threshold."""
from fractions import Fraction as F
from pathlib import Path
from itertools import product
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from quantized_probe import coefficient

def solve(probes,target,coarse_step,ratio,origin,early_cost,late_cost,groups,width_targets):
    ts=tuple(map(F,probes));t,q,p=map(F,(target,coarse_step,origin));n=len(ts)
    if not 3<=n<=7 or not F(1,16)<=q<=1 or not 0<=p<q or type(ratio)is not int or not 2<=ratio<=4:raise ValueError("invalid geometry")
    if any(len(w)!=n or any(type(c)is not int or not 1<=c<=20 for c in w) for w in (early_cost,late_cost)):raise ValueError("invalid prices")
    bounds=sorted(set(map(F,width_targets)))
    if not 1<=len(bounds)<=12 or bounds[0]<0:raise ValueError("invalid target widths")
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
    early=[sum(early_cost[i] for i in S) for S in slots]
    late=[sum(late_cost[i] for i in S) for S in slots]
    widths=[[E*max(d for (c,r),d in data.items() if spread[(c|(r&m))&~lost]<=2)
            for m in range(1<<n)] for lost in miss]
    out=[]
    full=range(1<<n); all_flags=(1<<len(miss))-1
    for goal in bounds:
        candidates=[None]*(len(miss)+1)
        for A in full:
            plans=[]
            for B in full:
                if A&B:continue
                u=sum(1<<j for j,W in enumerate(widths) if W[A|B]<=goal)
                if u:plans.append((late[B],B,u))
            for cap in sorted({c for c,_,_ in plans}):
                covers={}
                for c,B,u in plans:
                    if c<=cap:covers.setdefault(u,B)
                paths={0:()}
                for u,B in covers.items():
                    for seen,path in list(paths.items()):
                        end=seen|u
                        if end not in paths or len(path)+1<len(paths[end]):paths[end]=path+((B,u),)
                if all_flags not in paths:continue
                seq=paths[all_flags]
                for j in range(len(seq),len(miss)+1):
                    total=early[A]+cap
                    if candidates[j] is None or total<candidates[j][0]:candidates[j]=(total,A,seq)
        item=[]
        for L,z in enumerate(candidates[1:],1):
            policy=None
            if z is not None:
                total,A,seq=z; remaining=all_flags; branches=[]
                for B,u in seq:
                    assigned=u&remaining;remaining &= ~assigned
                    if not assigned:continue
                    branches.append(dict(erasure_indices=[j-1 for j in range(len(miss)) if assigned>>j&1],late_slots=list(slots[B]),late_price=late[B]))
                policy=dict(worst_budget=total,early_slots=list(slots[A]),labels=branches)
            item.append(dict(max_labels=L,policy=policy))
        out.append(dict(target_width=str(goal),label_frontier=item))
    return dict(targets=out,slot_index_base=0)

if __name__=='__main__':
    try:
        with open(sys.argv[1],'rb') as f:d=json.loads(f.read(16385))
        if set(d)!={'probes','target','coarse_step','ratio','origin','early_cost','late_cost','groups','width_targets'}:raise ValueError("unexpected fields")
        print(json.dumps(solve(**d),indent=2,sort_keys=True))
    except (ValueError,TypeError,IndexError,KeyError,OSError,ZeroDivisionError) as e:raise SystemExit(str(e))
