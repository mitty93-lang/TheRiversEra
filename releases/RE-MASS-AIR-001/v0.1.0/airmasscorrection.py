"""Compare archived weighing results with an exact equal-force buoyancy model."""
from fractions import Fraction as F
import json,re,sys

def num(x):
    if type(x) is int and abs(x)<10**21:return F(x)
    if isinstance(x,str) and len(x)<=30 and re.fullmatch(r'-?[0-9]+(?:/[1-9][0-9]*|\.[0-9]+)?',x):return F(x)
    raise ValueError('use bounded exact integers or quoted rationals')
def audit(rows):
    if not isinstance(rows,list) or not 1<=len(rows)<=1000:raise ValueError('expected 1 to 1000 rows')
    out=[]
    for r in rows:
        if not isinstance(r,list) or len(r)!=4:raise ValueError('expected indicated mass, air density, sample density and reference density')
        m,a,s,w=map(num,r)
        if m<=0 or a<0 or s<=a or w<=a:raise ValueError('positive mass and solid densities greater than air required')
        true=m*(1-a/w)/(1-a/s)
        out.append({'model_mass':str(true),'add_to_indicated_mass':str(true-m)})
    return {'weighings':out}

def main():
    try:
        if len(sys.argv)!=2:raise ValueError('usage: airmasscorrection.py readings.json')
        with open(sys.argv[1],'rb') as f:r=f.read(180001)
        if len(r)>180000:raise ValueError('input too large')
        print(json.dumps(audit(json.loads(r)),sort_keys=True))
    except (OSError,ValueError,RecursionError) as e:
        print(e,file=sys.stderr);return 2
    return 0
if __name__=='__main__':sys.exit(main())
