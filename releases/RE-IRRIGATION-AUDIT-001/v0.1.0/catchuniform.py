"""Compute exact distribution uniformity from saved equal-footprint catch volumes."""
from fractions import Fraction as F
import json,re,sys

def value(v):
    if type(v) is int and 0<=v<10**12:return F(v)
    if isinstance(v,str) and len(v)<=32 and re.fullmatch(r'[0-9]+(?:\.[0-9]+)?',v):
        return F(v)
    raise ValueError('volumes must be nonnegative integers or quoted decimal measurements')

def review(doc):
    if not isinstance(doc,dict) or set(doc)!={'zones'} or not isinstance(doc['zones'],dict) or not 1<=len(doc['zones'])<=50:
        raise ValueError('expected a zones object with 1 to 50 named collections')
    out={}
    for k,v in doc['zones'].items():
        if not 1<=len(k)<=80 or not isinstance(v,list) or not 4<=len(v)<=4000 or len(v)%4:
            raise ValueError('each zone needs 4 to 4000 equal-footprint readings and count divisible by four')
        a=list(map(value,v))
        total=sum(a,F(0));n=len(a)
        if not total:raise ValueError('uniformity undefined for zero total volume')
        mean=total/n
        q=sorted(a)[:n//4]
        low=sum(q,F(0))/(n//4)
        cu=100*(1-sum(abs(x-mean) for x in a)/total)
        out[k]={'count':n,'mean':str(mean),'lower_quarter_mean':str(low),
                'du_low_quarter_percent':str(100*low/mean),'christiansen_percent':str(cu)}
    return {'zones':out}

def main():
    try:
        if len(sys.argv)!=2:raise ValueError('usage: catchuniform.py case.json')
        with open(sys.argv[1],'rb') as f:r=f.read(260001)
        if len(r)>260000:raise ValueError('input too large')
        print(json.dumps(review(json.loads(r)),sort_keys=True))
    except (OSError,ValueError,RecursionError) as e:
        print(e,file=sys.stderr);return 2
    return 0
if __name__=='__main__':sys.exit(main())
