"""Exact calibrated precision/source-layout co-design with one unmarked source fault."""
from fractions import Fraction as F
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from group_resolution import solve as fixed_layout

def solve(probes,target,coarse_step,ratio,origin,costs,layouts):
    n=len(probes)
    if not 1<=len(layouts)<=20:raise ValueError('layout menu must be finite and nonempty')
    names=set(); outcomes=[]
    for key,price,G in layouts:
        if not isinstance(key,str) or not key or len(key)>32 or key in names or type(price)is not int or not 0<=price<=100:raise ValueError('invalid layout name or price')
        if not 1<=len(G)<=n or any(not g for g in G) or sorted(i for g in G for i in g)!=list(range(n)):raise ValueError('each layout must partition all reading slots once')
        names.add(key)
        local=fixed_layout(probes,target,coarse_step,ratio,origin,costs,G)['frontier']
        outcomes.append(dict(layout=key,activation_price=price,groups=G,frontier=local))
    rows=[]
    for x in outcomes:
        for p in x['frontier']:
            rows.append((x['activation_price']+p['budget'],F(p['width']),x['layout'],p['cheapest_masks']))
    answer=[];best=None
    for b in sorted({r[0] for r in rows}):
        W=min(w for a,w,*_ in rows if a<=b)
        if best is None or W<best:
            answer.append(dict(budget=b,width=str(W),choices=[dict(layout=k,fine_masks=s) for a,w,k,s in sorted(rows) if a==b and w==W]))
            best=W
    return dict(frontier=answer,per_layout=outcomes,slot_index_base=0)

if __name__=='__main__':
    try:
        with open(sys.argv[1],'rb') as f:d=json.loads(f.read(16385))
        if set(d)!={'probes','target','coarse_step','ratio','origin','costs','layouts'}:raise ValueError('unexpected fields')
        print(json.dumps(solve(**d),indent=2,sort_keys=True))
    except (ValueError,TypeError,IndexError,KeyError,OSError,ZeroDivisionError) as e:raise SystemExit(str(e))
