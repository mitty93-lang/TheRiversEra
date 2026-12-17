"""Exact fine-resolution allocation under a hard slot budget."""
from fractions import Fraction as F
from itertools import combinations,product
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from quantized_probe import coefficient

def solve(probes,target,coarse_step,ratio,origin,errors):
    ts=tuple(map(F,probes));t,q,p=map(F,(target,coarse_step,origin));n=len(ts)
    if not 3<=n<=7 or not F(1,16)<=q<=1 or not 0<=p<q or type(ratio)is not int or not 2<=ratio<=4 or type(errors)is not int or errors not in [0,1]:raise ValueError('invalid precision, grid origin or budget dimensions')
    fine=q/ratio
    lines=[coefficient(x,'tail') for x in ts]
    cuts={-F(1),F(1)}
    for a,b in lines:
        if b:
            for k in range((a-abs(b)-p)//fine,(a+abs(b)-p)//fine+1):
                x=(p+k*fine-a)/b
                if -1<x<1:cuts.add(x)
    cuts=sorted(cuts)
    def bins(x):return tuple((a+b*x-p)//fine for a,b in lines)
    spans=[(bins(x),x,x) for x in cuts]+[(bins((x+y)/2),x,y) for x,y in zip(cuts,cuts[1:])]
    # Each record summarizes an ambiguity obstruction by its coarse distance
    # and the positions where only refinement can distinguish the two laws.
    records={}
    for (u,a,_),(v,_,b) in product(spans,repeat=2):
        d=sum(x//ratio!=y//ratio for x,y in zip(u,v))
        if d>2*errors:continue
        mask=sum(1<<i for i,(x,y) in enumerate(zip(u,v)) if x!=y and x//ratio==y//ratio)
        key=d,mask
        if b-a>records.get(key,-F(3)):records[key]=b-a
    E=abs(coefficient(t,'excess')[1])
    out=[]
    greedy=sorted(range(n),key=lambda i:(-abs(lines[i][1]),i))
    def obj(A):
        m=sum(1<<i for i in A)
        return E*max(w for (d,mask),w in records.items() if d+(mask&m).bit_count()<=2*errors)
    for budget in range(n+1):
        vals=[(obj(I),I) for I in combinations(range(n),budget)]
        best=min(w for w,_ in vals)
        out.append(dict(fine_budget=budget,best_width=str(best),optimal_slots=[list(I) for w,I in vals if w==best],slope_greedy_width=str(obj(greedy[:budget]))))
    return dict(frontier=out,slot_index_base=0)

if __name__=='__main__':
    try:
        with open(sys.argv[1],'rb') as f:d=json.loads(f.read(16385))
        if set(d)!={'probes','target','coarse_step','ratio','origin','errors'}:raise ValueError('unexpected fields')
        print(json.dumps(solve(**d),indent=2,sort_keys=True))
    except (ValueError,TypeError,IndexError,KeyError,OSError,ZeroDivisionError) as e:raise SystemExit(str(e))
