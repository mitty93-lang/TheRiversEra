"""Exact tradeoff of protected and ordinary availability bits under one marked erasure."""
from fractions import Fraction as F
from pathlib import Path
from itertools import product,combinations_with_replacement
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from quantized_probe import coefficient

def solve(probes,target,coarse_step,ratio,origin,costs,groups,width_target,budgets,max_bits,max_protected):
    ts=tuple(map(F,probes));t,q,p=map(F,(target,coarse_step,origin));n=len(ts)
    if not 3<=n<=7 or not F(1,16)<=q<=1 or not 0<=p<q or type(ratio)is not int or not 2<=ratio<=4:raise ValueError("invalid geometry")
    if len(costs)!=n or any(type(c)is not int or not 1<=c<=20 for c in costs):raise ValueError("invalid prices")
    goal=F(width_target)
    if goal<0 or not 1<=len(budgets)<=10 or any(type(b)is not int or not 0<=b<=150 for b in budgets) or type(max_bits)is not int or not 0<=max_bits<=6 or type(max_protected)is not int or not 0<=max_protected<=3:raise ValueError("invalid width, spend, or bit menu")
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
    W=[[E*max(d for (c,r),d in data.items() if spread[(c|(r&m))&~lost]<=2)
        for m in range(1<<n)] for lost in miss]
    states=len(miss)
    if states>5:raise ValueError("this exact enumerator supports at most five status states")
    results=[]
    for budget in sorted(set(budgets)):
        coverage={}
        for m,c in enumerate(prices):
            if c<=budget:
                u=sum(1<<j for j in range(states) if W[j][m]<=goal)
                if u:coverage.setdefault(u,m)
        choices=[next((m for a,m in coverage.items() if u&~a==0),None) for u in range(1<<states)]
        feasible=[]
        incompatible=[(i,j) for i in range(states) for j in range(i+1,states)
                      if choices[(1<<i)|(1<<j)] is None]
        for pbits in range(max_protected+1):
            for ordinary in range(max_bits-pbits+1):
                nbits=pbits+ordinary
                if any(choices[1<<j] is None for j in range(states)):
                    feasible.append(dict(protected_bits=pbits,ordinary_bits=ordinary,feasible=False,encoders_tested=0));continue
                witness=None;tested=0
                caps=1<<(states-1)
                for A in combinations_with_replacement(range(caps),ordinary):
                    for B in combinations_with_replacement(range(caps),pbits):
                        tested+=1;C=A+B
                        code=[0]+[sum(1<<i for i,k in enumerate(C) if k>>(j-1)&1) for j in range(1,states)]
                        def separated(a,b):
                            diff=a^b;dp=(diff>>ordinary).bit_count();do=(diff&((1<<ordinary)-1)).bit_count()
                            return dp>=2 or (dp==1 and do>=3) or (dp==0 and do>=4)
                        if any(not separated(code[i],code[j]) for i,j in incompatible):continue
                        got={}
                        for lost in [-1,*range(nbits)]:
                            valid=[k for k in range(ordinary) if k!=lost]
                            for j,a in enumerate(code):
                                base=a if lost<0 else a&~(1<<lost)
                                for r in [base]+[base^(1<<k) for k in valid]:
                                    key=lost,r;got[key]=got.get(key,0)|(1<<j)
                        if all(choices[u] is not None for u in got.values()):
                            witness=dict(code_by_status=code,received_actions=[dict(erased_position=l,word=r,precision_slots=list(slots[choices[u]]))
                                         for (l,r),u in sorted(got.items())]);break
                    if witness is not None:break
                row=dict(protected_bits=pbits,ordinary_bits=ordinary,feasible=witness is not None,encoders_tested=tested)
                if witness is not None:row["witness"]=witness
                feasible.append(row)
        results.append(dict(budget=budget,bit_frontier=feasible))
    return dict(target_width=str(goal),status_order=[-1]+list(range(states-1)),results=results)

if __name__=='__main__':
    try:
        with open(sys.argv[1],'rb') as f:d=json.loads(f.read(16385))
        if set(d)!={'probes','target','coarse_step','ratio','origin','costs','groups','width_target','budgets','max_bits','max_protected'}:raise ValueError("unexpected fields")
        print(json.dumps(solve(**d),indent=2,sort_keys=True))
    except (ValueError,TypeError,IndexError,KeyError,OSError,ZeroDivisionError) as e:raise SystemExit(str(e))
