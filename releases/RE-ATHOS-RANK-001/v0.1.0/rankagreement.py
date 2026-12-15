"""Compute tie-aware Spearman rank correlation with exact squared magnitude."""
import json,sys,re
from fractions import Fraction as F
from decimal import Decimal,localcontext

def ranks(a):
    order=sorted(range(len(a)),key=a.__getitem__)
    result=[0]*len(a)
    i=0
    while i<len(a):
        j=i+1
        while j<len(a) and a[order[j]]==a[order[i]]:j+=1
        for k in order[i:j]:result[k]=i+j+1
        i=j
    return result

def audit(rows):
    if not isinstance(rows,list) or not 2<=len(rows)<=10000:raise ValueError('expected 2 to 10000 paired rows')
    def num(a):
        if type(a) is int and abs(a)<10**35:return F(a)
        if isinstance(a,str) and len(a)<=40 and re.fullmatch(r'-?[0-9]+(?:/[1-9][0-9]*|\.[0-9]+)?',a):return F(a)
        raise ValueError('values must be exact rationals')
    if any(not isinstance(r,list) or len(r)!=2 for r in rows):raise ValueError('expected pairs')
    x,y=(ranks([num(t) for t in col]) for col in zip(*rows))
    m=len(rows)+1
    a,b=[i-m for i in x],[j-m for j in y]
    p=sum(i*j for i,j in zip(a,b)); q=sum(i*i for i in a)*sum(j*j for j in b)
    if not q:raise ValueError('correlation undefined for a constant column')
    f=F(p*p,q)
    with localcontext() as ct:
        ct.prec=36
        d=(Decimal(f.numerator)/Decimal(f.denominator)).sqrt()
        if p<0:d=-d
        return {'pairs':len(rows),'rho':str(d.quantize(Decimal('0.00000001'))),'rho_squared_exact':str(f)}
def main():
    try:
        if len(sys.argv)!=2:raise ValueError('usage: rankagreement.py pairs.json')
        with open(sys.argv[1],'rb') as f:r=f.read(262145)
        if len(r)>262144:raise ValueError('file too large')
        print(json.dumps(audit(json.loads(r)),sort_keys=True))
    except (ValueError,OSError,RecursionError) as e:
        print(e,file=sys.stderr);return 2
    return 0
if __name__=='__main__':sys.exit(main())
