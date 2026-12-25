"""Find every minimizer of a finite exact weighted absolute-loss problem."""
from fractions import Fraction as F
from collections import defaultdict
import json,re,sys

def number(v):
    if type(v) is int and abs(v)<10**29:return F(v)
    if isinstance(v,str) and len(v)<=32 and re.fullmatch(r'-?[0-9]+(?:/[1-9][0-9]*|\.[0-9]+)?',v):return F(v)
    raise ValueError('expected bounded exact integers or quoted rationals')

def audit(rows):
    if not isinstance(rows,list) or not 1<=len(rows)<=4000 or any(not isinstance(r,list) or len(r)!=2 for r in rows):
        raise ValueError('expected 1 to 4000 [value,weight] rows')
    merged=defaultdict(F)
    for r in rows:
        x,w=map(number,r)
        if w<0:raise ValueError('weights must be nonnegative')
        if w:merged[x]+=w
    if not merged:raise ValueError('at least one weight must be positive')
    items=sorted(merged.items());total=sum(merged.values());a=F(0);lo=hi=None
    for i,(x,w) in enumerate(items):
        a+=w
        if 2*a>=total:
            lo=x
            hi=items[i+1][0] if 2*a==total else x
            break
    return {'minimizer_interval':list(map(str,(lo,hi))),
            'minimum_total_loss':str(sum(w*abs(x-lo) for x,w in items)),
            'midpoint':str((lo+hi)/2),'positive_weight_total':str(total)}
def main():
    try:
        if len(sys.argv)!=2:raise ValueError('usage: medianinterval.py case.json')
        with open(sys.argv[1],'rb') as f:r=f.read(262145)
        if len(r)>262144:raise ValueError('input too large')
        print(json.dumps(audit(json.loads(r)),sort_keys=True))
    except (OSError,ValueError,RecursionError) as e:
        print(e,file=sys.stderr);return 2
    return 0
if __name__=='__main__':sys.exit(main())
