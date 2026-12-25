"""Find a circle through three points and classify probes without rounding."""
from fractions import Fraction as F
import json,re,sys

def point(a):
    if not isinstance(a,list) or len(a)!=2:raise ValueError('expected coordinate pair')
    out=[]
    for x in a:
        if type(x) is int and abs(x)<10**36:pass
        elif not isinstance(x,str) or len(x)>40 or not re.fullmatch(r'-?[0-9]+(?:/[1-9][0-9]*|\.[0-9]+)?',x):raise ValueError('expected bounded rational coordinates')
        out.append(F(x))
    return out

def norm(x,y):return x*x+y*y

def audit(doc):
    if not isinstance(doc,dict) or set(doc)!={'points','probes'}:raise ValueError('expected points and probes')
    p,q=doc['points'],doc['probes']
    if not isinstance(p,list) or len(p)!=3 or not isinstance(q,list) or len(q)>2000:raise ValueError('expected three points and up to 2000 probes')
    (x,y),(r,s),(t,u)=map(point,p)
    a,b,c,d=r-x,s-y,t-x,u-y
    det=2*(a*d-b*c)
    if not det:raise ValueError('defining points are collinear or repeated')
    g,h=norm(a,b),norm(c,d)
    X,Y=x+(g*d-b*h)/det,y+(a*h-g*c)/det
    rad=norm(X-x,Y-y)
    results=[]
    for j,k in map(point,q):
        delta=norm(j-X,k-Y)-rad
        results.append({'squared_distance_minus_radius_squared':str(delta),
                        'status':'inside' if delta<0 else 'outside' if delta>0 else 'boundary'})
    return {'center':list(map(str,(X,Y))), 'radius_squared':str(rad),'probes':results}

def main():
    try:
        if len(sys.argv)!=2:raise ValueError('usage: circlethrough.py case.json')
        with open(sys.argv[1],'rb') as f: r=f.read(262145)
        if len(r)>262144:raise ValueError('input too large')
        print(json.dumps(audit(json.loads(r)),sort_keys=True))
    except (OSError,ValueError,RecursionError) as e:
        print(e,file=sys.stderr);return 2
    return 0
if __name__=='__main__':sys.exit(main())
