"""Reconcile historical grain mass readings against water-only shrink."""
from fractions import Fraction as F
import sys,json,re
def n(x):
    if type(x) is int and abs(x)<10**24:return F(x)
    if isinstance(x,str) and len(x)<=35 and re.fullmatch(r'-?[0-9]+(?:/[1-9][0-9]*|\.[0-9]+)?',x):return F(x)
    raise ValueError('expected exact integer or quoted rational')
def audit(rows):
    if not isinstance(rows,list) or not 1<=len(rows)<=1000:raise ValueError('expected a list of batch rows')
    out=[]
    for r in rows:
        if not isinstance(r,list) or len(r) not in (3,4):raise ValueError('expected initial mass, moisture percent, final moisture percent and optional observed mass')
        m,p,q=map(n,r[:3]); observed=n(r[3]) if len(r)==4 else None
        if m<=0 or not 0<=q<=p<100 or (observed is not None and observed<=0):
            raise ValueError('positive masses and nonincreasing moisture from 0 to below 100 required')
        dry=m*(100-p)/100
        final=dry*100/(100-q)
        v={'dry_mass_initial':str(dry),'water_only_final_mass':str(final),'water_only_mass_removed':str(m-final)}
        v['observed_minus_initial_dry_mass']=None if observed is None else str(observed*(100-q)/100-dry)
        out.append(v)
    return {'batches':out}
def main():
    try:
        if len(sys.argv)!=2:raise ValueError('usage: grainmassbalance.py file.json')
        with open(sys.argv[1],'rb') as f:r=f.read(180001)
        if len(r)>180000:raise ValueError('input too large')
        print(json.dumps(audit(json.loads(r)),sort_keys=True))
    except (OSError,ValueError,RecursionError) as e:
        print(e,file=sys.stderr);return 2
    return 0
if __name__=='__main__':sys.exit(main())
