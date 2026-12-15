"""Certified safety-factor grid bounds under ideal static tether budgets."""
import argparse,json,re
from fractions import Fraction as F
from pathlib import Path

def val(v):
    if type(v) is int and 0<=v<=10**12:return F(v)
    if isinstance(v,str) and re.fullmatch(r'[0-9]{1,12}(?:/[1-9][0-9]{0,5}|\.[0-9]{1,6})?',v):return F(v)
    raise ValueError('expected bounded nonnegative rational')
def exponential(x,n):
    term=total=F(1)
    for j in range(1,n+1):
        term=term*x/j;total+=term
    first=term*x/(n+1);ratio=x/(n+2)
    return total,total+first/(1-ratio)
def evaluate(raw,f,n):
    start,segs=raw
    tl=tu=start;ml=mu=F(0)
    for length,k,g,jump in segs:
        tl+=jump;tu+=jump
        lo,hi=exponential(length*k*g*f,n)
        if g:
            ml+=tl*(lo-1)/g;mu+=tu*(hi-1)/g
        else:
            ml+=tl*length*k*f;mu+=tu*length*k*f
        tl*=lo;tu*=hi
    return tl,tu,ml,mu
def solve(x):
    if not isinstance(x,dict) or set(x)!={'anchor_n','segments','max_mass_kg','max_terminal_n'}:
        raise ValueError('expected anchor, segments and both budgets')
    base,T,M=map(val,[x['anchor_n'],x['max_terminal_n'],x['max_mass_kg']])
    segs=x['segments']
    if base<=0 or not isinstance(segs,list) or not 1<=len(segs)<=12:raise ValueError('expected positive anchor and 1–12 segments')
    rows=[]
    for row in segs:
        if not isinstance(row,list) or len(row)!=5:raise ValueError('expected [length_m,density,ultimate_pa,g,jump_n]')
        l,d,s,g,j=map(val,row)
        if not l*d*s:raise ValueError('length, density and strength must be positive')
        rows.append((l,d/s,g,j))
    if 5*sum(l*k*g for l,k,g,j in rows)>12:raise ValueError('study needs total exponent at factor five at most twelve')
    def get(k):
        for n in (36,64,100):
            tl,tu,ml,mu=evaluate((base,rows),F(k,1000),n)
            if tu<=T and mu<=M:return 'fits', (tl,tu,ml,mu)
            if tl>T or ml>M:return 'exceeds',(tl,tu,ml,mu)
        return 'unresolved',(tl,tu,ml,mu)
    # First index not proven to fit; separately first proven over budget.
    def edge(pred):
        a,b=999,5001
        while b-a>1:
            m=(a+b)//2
            if pred(get(m)[0]):a=m
            else:b=m
        return a,b
    best,_=edge(lambda x:x=='fits'); _,first= edge(lambda x:x!='exceeds')
    ceiling=min(5000,first-1)
    def witness(k):
        if k not in range(1000,5001):return None
        status,u=get(k)
        # Round only report bounds, outward, to micro-units.
        def outward(v,up):
            n=v.numerator*1000000;d=v.denominator
            return (n+d-1)//d if up else n//d
        return dict(factor_milli=k,status=status,terminal_micronewton=[outward(u[0],False),outward(u[1],True)],
                    mass_microkg=[outward(u[2],False),outward(u[3],True)])
    return dict(largest_proven_factor_milli=best if best>=1000 else None,
                largest_possible_factor_milli=ceiling if ceiling>=1000 else None,
                proven_candidate=witness(best),first_proven_excess=witness(first))
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('input',type=Path);a=p.parse_args()
    try:
        with a.input.open('rb') as f:raw=f.read(8193)
        if len(raw)>8192:raise ValueError('input exceeds 8 KiB')
        r=solve(json.loads(raw))
    except (ValueError,OSError,RecursionError) as e:p.exit(2,f'tetherbudget: {e}\n')
    print(json.dumps(r,indent=2))
if __name__=='__main__':main()
