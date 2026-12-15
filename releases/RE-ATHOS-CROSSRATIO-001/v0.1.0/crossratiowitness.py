"""Compare exact cross-ratios of ordered points on the projective real line."""
from fractions import Fraction as F
import json,re,sys

def point(t):
    if t=='inf':return F(1),F(0)
    if type(t) is int and abs(t)<10**24:return F(t),F(1)
    if isinstance(t,str) and len(t)<=40 and re.fullmatch(r'-?[0-9]+(?:/[1-9][0-9]*|\.[0-9]+)?',t):
        return F(t),F(1)
    raise ValueError('expected bounded integer or quoted rational point or inf')
def ratio(q):
    if not isinstance(q,list) or len(q)!=4:raise ValueError('quartet must have four ordered points')
    a,b,c,d=p=list(map(point,q))
    if len(set(p))!=4:raise ValueError('quartet points must be distinct')
    def det(u,v):return u[0]*v[1]-u[1]*v[0]
    return det(a,c)*det(b,d)/(det(a,d)*det(b,c))
def audit(obj):
    if not isinstance(obj,dict) or set(obj)!={'left','right'}:raise ValueError('expected left and right quartets')
    a,b=(ratio(obj[k]) for k in ('left','right'))
    return {'left_cross_ratio':str(a),'right_cross_ratio':str(b),'projectively_consistent':a==b}
def main():
    try:
        if len(sys.argv)!=2:raise ValueError('usage: crossratiowitness.py case.json')
        with open(sys.argv[1],'rb') as f:r=f.read(8193)
        if len(r)>8192:raise ValueError('input too large')
        print(json.dumps(audit(json.loads(r)),sort_keys=True))
    except (OSError,ValueError,RecursionError) as e:
        print(e,file=sys.stderr);return 2
    return 0
if __name__=='__main__':sys.exit(main())
