"""Review percent-finer grain-size data without extrapolating outside sieve coverage."""
from decimal import Decimal as D, InvalidOperation, localcontext
import json, re, sys

def num(x):
    if type(x) not in (int,str) or len(str(x))>32 or not re.fullmatch(r'[0-9]+(?:\.[0-9]+)?',str(x)):
        raise ValueError('expected decimal numbers')
    d=D(x)
    if d>1000000 or (d and d.adjusted() < -12):raise ValueError('unsupported numeric magnitude')
    return d

def report(doc):
    if not isinstance(doc,dict) or set(doc)!={'sieves_mm_pct','percentiles'}:raise ValueError('expected sieves_mm_pct and percentiles')
    a,p=doc['sieves_mm_pct'],doc['percentiles']
    if not isinstance(a,list) or not 2<=len(a)<=100 or not isinstance(p,list) or not 1<=len(p)<=100 or any(not isinstance(r,list) or len(r)!=2 for r in a):
        raise ValueError('invalid sieve or percentile collections')
    rows=[tuple(map(num,r)) for r in a]
    if any(x<=0 or y>100 for x,y in rows) or any(x>=u or y>v for (x,y),(u,v) in zip(rows,rows[1:])):
        raise ValueError('diameters must increase and percentages must not decrease')
    out=[]
    with localcontext() as ct:
        ct.prec=45
        for raw in p:
            n=num(raw)
            if not 0<n<100:raise ValueError('percentiles must be between 0 and 100')
            same=[x for x,y in rows if n==y]
            if len(same)>1: status='plateau'; ans=None; bracket=[str(same[0]),str(same[-1])]
            elif same: status='observed'; ans=str(same[0]); bracket=None
            elif n<rows[0][1] or n>rows[-1][1]:status='outside';ans=bracket=None
            else:
                x,a,y,b=next((x,a,y,b) for (x,a),(y,b) in zip(rows,rows[1:]) if a<n<b)
                w=(n-a)/(b-a);ans=str(((1-w)*x.ln()+w*y.ln()).exp().quantize(D('0.000000000000001')))
                if D(ans)<=0: raise ValueError('unrepresentable interpolated result')
                status='interpolated';bracket=[str(x),str(y)]
            out.append({'percentile':str(n),'status':status,'diameter_mm':ans,'sieve_bounds_mm':bracket})
    return {'results':out}
def main():
    try:
        if len(sys.argv)!=2:raise ValueError('usage: sievedocket.py case.json')
        with open(sys.argv[1],'rb') as f:r=f.read(262145)
        if len(r)>262144:raise ValueError('input too large')
        print(json.dumps(report(json.loads(r)),sort_keys=True))
    except (OSError,ValueError,InvalidOperation,RecursionError) as e:
        print(e,file=sys.stderr);return 2
    return 0
if __name__=='__main__':sys.exit(main())
