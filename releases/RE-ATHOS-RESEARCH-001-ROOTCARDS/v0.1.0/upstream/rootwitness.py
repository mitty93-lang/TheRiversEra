"""Count distinct real roots on a rational interval using exact Sturm signs."""
from fractions import Fraction as F
import json,re,sys
def n(x):
    if type(x) is int and abs(x)<10**15:return F(x)
    if isinstance(x,str) and len(x)<=20 and re.fullmatch(r'-?[0-9]+(?:/[1-9][0-9]*|\.[0-9]+)?',x):return F(x)
    raise ValueError('expected bounded exact coefficients and endpoints')
def trimmed(p):
    while p and not p[-1]:p.pop()
    return p
def remainder(a,b):
    a=list(a)
    while len(a)>=len(b):
        k=len(a)-len(b);q=a[-1]/b[-1]
        for i,x in enumerate(b):a[i+k]-=q*x
        trimmed(a)
    return a
def evalp(p,x):
    y=F(0)
    for a in reversed(p):y=y*x+a
    return y
def count(doc):
    if not isinstance(doc,dict) or set(doc)!={'coefficients','interval'}:raise ValueError('expected coefficients and interval')
    q,i=doc['coefficients'],doc['interval']
    if not isinstance(q,list) or not 1<=len(q)<=17 or not isinstance(i,list) or len(i)!=2:raise ValueError('invalid coefficient count or interval')
    p=trimmed(list(map(n,q)));a,b=map(n,i)
    if not p or a>=b:raise ValueError('zero polynomial or unordered interval')
    if not evalp(p,a) or not evalp(p,b):raise ValueError('root at interval endpoint')
    seq=[p]
    if len(p)>1:
        seq.append([k*x for k,x in enumerate(p) if k])
        while True:
            r=remainder(*seq[-2:])
            if not r:break
            scale=abs(r[-1]);seq.append([-v/scale for v in r])
    def signs(x):return ''.join('+' if v>0 else '-' if v<0 else '0' for v in (evalp(s,x) for s in seq))
    A,B=signs(a),signs(b)
    def variation(s):
        t=s.replace('0','');return sum(p!=q for p,q in zip(t,t[1:]))
    return {'distinct_roots':variation(A)-variation(B),'left_signs':A,'right_signs':B,
            'sturm_degrees':[len(s)-1 for s in seq]}
def main():
    try:
        if len(sys.argv)!=2:raise ValueError('usage: rootwitness.py case.json')
        with open(sys.argv[1],'rb') as f:r=f.read(16385)
        if len(r)>16384:raise ValueError('input too large')
        print(json.dumps(count(json.loads(r)),sort_keys=True))
    except (OSError,ValueError,RecursionError) as e:
        print(e,file=sys.stderr);return 2
    return 0
if __name__=='__main__':sys.exit(main())
