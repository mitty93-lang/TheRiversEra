"""Sharp periodic reservoir capacity under budgeted adverse energy variation."""
import argparse,json,re
from fractions import Fraction as F
from pathlib import Path

def q(x):
    if type(x) is int and abs(x)<=10**8:return F(x)
    if isinstance(x,str) and re.fullmatch(r'-?[0-9]{1,8}(?:/[1-9][0-9]{0,5}|\.[0-9]{1,6})?',x):return F(x)
    raise ValueError('expected bounded rational numbers')
def solve(x):
    if not isinstance(x,dict) or set(x)!={'steps','budget'}:raise ValueError('expected steps and budget')
    a=x['steps'];budget=q(x['budget'])
    if not isinstance(a,list) or not 1<=len(a)<=48 or not 0<=budget<=len(a):
        raise ValueError('invalid step count or uncertainty budget')
    clean=[]
    for row in a:
        if not isinstance(row,list) or len(row)!=2:raise ValueError('expected [nominal_wh,maximum_shortfall_wh]')
        d,w=map(q,row)
        if w<0:raise ValueError('maximum shortfall must be nonnegative')
        clean.append((d,w))
    n=len(a)
    def adversary(indices):
        remaining=budget; vals=[F(0)]*n
        for i in sorted(indices,key=lambda i:(-clean[i][1],i)):
            vals[i]=min(remaining,F(1));remaining-=vals[i]
            if not remaining:break
        return vals
    def net(v):return [d-w*s for (d,w),s in zip(clean,v)]
    v=adversary(range(n));cycle=net(v);minimum=sum(cycle)
    if minimum<0:return dict(robust_feasible=False,lowest_cycle_wh=str(minimum),adverse_allocation=list(map(str,v)),adverse_net_wh=list(map(str,cycle)))
    best=F(0);start=length=0;winner=[F(0)]*n
    for i in range(n):
        for k in range(1,n+1):
            w=[(i+j)%n for j in range(k)]
            v=adversary(w)
            deficit=sum(clean[j][1]*v[j]-clean[j][0] for j in w)
            if deficit>best:best,start,length,winner=deficit,i,k,v
    return dict(robust_feasible=True,lowest_cycle_wh=str(minimum),required_capacity_wh=str(best),
        binding_window=dict(start=start,length=length,wraps=start+length>n),
        adverse_allocation=list(map(str,winner)),adverse_net_wh=list(map(str,net(winner))))
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('input',type=Path);a=p.parse_args()
    try:
        with a.input.open('rb') as f:raw=f.read(8193)
        if len(raw)>8192:raise ValueError('input exceeds 8 KiB')
        r=solve(json.loads(raw))
    except (OSError,ValueError,RecursionError) as e:p.exit(2,f'reserveenvelope: {e}\n')
    print(json.dumps(r,indent=2))
if __name__=='__main__':main()
