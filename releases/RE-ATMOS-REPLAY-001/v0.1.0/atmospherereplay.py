"""Review nominal lower-troposphere conditions under the 1976 standard atmosphere."""
import json,math,sys
R=6356766
T0=288.15
L=.0065
E=9.80665*.0289644/(8.31432*L)
def run(data):
    if not isinstance(data,list) or not 1<=len(data)<=2000:
        raise ValueError('expected 1 to 2000 requested heights')
    out=[]
    for z in data:
        if type(z) not in (int,float) or not 0<=z<=10000:
            raise ValueError('geometric altitude must be 0 to 10000 m')
        h=R*z/(R+z)
        t=T0-L*h
        p=101325*(t/T0)**E
        out.append({'geometric_m':z,'geopotential_m':round(h,3),'temperature_k':round(t,3),'pressure_pa':round(p,3)})
    return {'reference_conditions':out}
def main():
    try:
        if len(sys.argv)!=2:raise ValueError('usage: atmospherereplay.py heights.json')
        with open(sys.argv[1],'rb') as f:r=f.read(32769)
        if len(r)>32768:raise ValueError('input too large')
        print(json.dumps(run(json.loads(r)),sort_keys=True))
    except (OSError,ValueError,RecursionError) as e:
        print(e,file=sys.stderr);return 2
    return 0
if __name__=='__main__':sys.exit(main())
