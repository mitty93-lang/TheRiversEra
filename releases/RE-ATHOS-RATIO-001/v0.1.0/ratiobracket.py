"""Find provably tight one-sided rational brackets under a denominator limit."""
from fractions import Fraction as F
import json,re,sys

def solve(doc):
    if not isinstance(doc,dict) or set(doc)!={'targets','max_denominator'}:raise ValueError('expected targets and max_denominator')
    ts,N=doc['targets'],doc['max_denominator']
    if type(N) is not int or not 1<=N<=100000 or not isinstance(ts,list) or not 1<=len(ts) or len(ts)*N>2000000:
        raise ValueError('denominator must be 1 to 100000 and search budget at most 2000000')
    out=[]
    for raw in ts:
        if type(raw) is int and abs(raw)<10**38:pass
        elif not isinstance(raw,str) or len(raw)>40 or not re.fullmatch(r'-?[0-9]+(?:/[1-9][0-9]*|\.[0-9]+)?',raw):
            raise ValueError('targets must use exact integers or quoted rational numbers')
        x=F(raw); p,d=x.numerator,x.denominator
        if d<=N: L=U=x
        else:
            ln,ld=p//d,1; un,ud=ln+1,1
            for q in range(2,N+1):
                low=p*q//d; high=low+1
                if low*ld>ln*q:ln,ld=low,q
                if high*ud<un*q:un,ud=high,q
            L,U=F(ln,ld),F(un,ud)
        near=min((L,U),key=lambda r:(abs(x-r),r.denominator,r))
        out.append({'nearest':str(near),'lower':str(L),'upper':str(U),
                    'lower_error':str(x-L),'upper_error':str(U-x)})
    return {'max_denominator':N,'results':out}

def main():
    try:
        if len(sys.argv)!=2:raise ValueError('usage: ratiobracket.py case.json')
        with open(sys.argv[1],'rb') as f:r=f.read(262145)
        if len(r)>262144:raise ValueError('file too large')
        print(json.dumps(solve(json.loads(r)),sort_keys=True))
    except (OSError,ValueError,RecursionError) as e:
        print(e,file=sys.stderr);return 2
    return 0
if __name__=='__main__':sys.exit(main())
