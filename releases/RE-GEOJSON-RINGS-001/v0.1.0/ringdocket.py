"""Audit closure and winding in saved 2-D GeoJSON polygons."""
from fractions import Fraction as F
import json,re,sys
def number(s):
    if len(s)>35 or not re.fullmatch(r'-?[0-9]+(?:\.[0-9]+)?(?:[eE][+-]?[0-9]{1,2})?',s):raise ValueError('invalid coordinate number')
    return F(s)
def audit(d):
    if not isinstance(d,dict) or d.get('type') not in ('Polygon','MultiPolygon') or not isinstance(d.get('coordinates'),list):
        raise ValueError('expected a Polygon or MultiPolygon geometry')
    polys=[d['coordinates']] if d['type']=='Polygon' else d['coordinates']
    if not polys:raise ValueError('empty geometry')
    result=[]
    for i,poly in enumerate(polys,1):
        if not isinstance(poly,list) or not poly:raise ValueError('polygon has no rings')
        for j,r in enumerate(poly,1):
            if not isinstance(r,list) or not 4<=len(r)<=10000:raise ValueError('expected rings of 4 to 10000 positions')
            if any(not isinstance(q,list) or len(q)!=2 or not all(type(t) in (F,int) for t in q) or abs(q[0])>180 or abs(q[1])>90 for q in r):
                raise ValueError('expected numeric longitude/latitude positions')
            orient='not_assessed'
            if r[0]!=r[-1]:status='unclosed'
            elif any(abs(q[0]-p[0])>=180 for p,q in zip(r,r[1:])):status='antimeridian_review'
            else:
                a=sum(p[0]*q[1]-p[1]*q[0] for p,q in zip(r,r[1:]))
                orient='ccw' if a>0 else 'cw' if a<0 else 'zero_signed_area'
                status='ok' if orient==('ccw' if j==1 else 'cw') else 'zero_signed_area' if not a else 'unexpected_winding'
            result.append({'polygon':i,'ring':j,'status':status,'winding':orient})
    return {'findings':sum(r['status']!='ok' for r in result),'rings':result}
def main():
    try:
        if len(sys.argv)!=2:raise ValueError('usage: ringdocket.py geometry.json')
        with open(sys.argv[1],'rb') as f:r=f.read(1000001)
        if len(r)>1000000:raise ValueError('input too large')
        x=audit(json.loads(r,parse_float=number,parse_int=number,parse_constant=number))
        print(json.dumps(x,sort_keys=True))
        return 1 if x['findings'] else 0
    except (OSError,ValueError,RecursionError) as e:
        print(e,file=sys.stderr);return 2
if __name__=='__main__':sys.exit(main())
