import argparse,hashlib,json,sys
from decimal import Decimal
from pathlib import Path
def angle(v,lim):
    if type(v) not in (int,Decimal) or not -lim<=v<=lim:raise ValueError('invalid longitude/latitude')
    return v
def position(a):
    if not isinstance(a,list) or len(a)!=2:raise ValueError('only 2D positions supported')
    return angle(a[0],180),angle(a[1],90)
def points(o,depth=0):
    if depth>10 or not isinstance(o,dict) or 'crs' in o:raise ValueError('invalid collection or explicit CRS unsupported')
    kind=o.get('type')
    if kind=='Point': yield position(o.get('coordinates'))
    elif kind=='MultiPoint':
        a=o.get('coordinates')
        if not isinstance(a,list):raise ValueError('invalid multipoint coordinates')
        for i in a:yield position(i)
    elif kind=='Feature':
        yield from points(o.get('geometry'),depth+1)
    elif kind=='FeatureCollection':
        a=o.get('features')
        if not isinstance(a,list):raise ValueError('invalid feature array')
        for v in a:yield from points(v,depth+1)
    else:raise ValueError('only point-based GeoJSON is supported')
def distance(a,b):return (b-a+360)%360
def audit(raw):
    o=json.loads(raw,parse_float=Decimal)
    pts=list(points(o))
    if not pts:raise ValueError('at least one point is required')
    xs=sorted(set((x+180)%360-180 for x,y in pts));ys=[y for x,y in pts]
    all_gaps=[(distance(a,b),b,a) for a,b in zip(xs,xs[1:]+xs[:1])] if len(xs)>1 else [(360,xs[0],xs[0])]
    longest=max(x[0] for x in all_gaps)
    choices=sorted((a,b) for v,a,b in all_gaps if v==longest)
    w,e=choices[0]; s,n=min(ys),max(ys)
    decl=o.get('bbox')
    result=dict(input_sha256=hashlib.sha256(raw).hexdigest(),point_count=len(pts),computed_bbox=list(map(float,(w,s,e,n))),
        longitude_span_deg=float(360-longest),crosses_antimeridian=w>e,tied_minimal_extent=len(choices)>1)
    if decl is not None:
        if not isinstance(decl,list) or len(decl)!=4:raise ValueError('expected 2D bbox')
        dw,ds=position(decl[:2]);de,dn=position(decl[2:])
        if ds>dn:raise ValueError('bbox latitude is reversed')
        width=de-dw if de>=dw else distance(dw,de)
        result.update(declared_span_deg=float(width),declared_contains_all=all(ds<=y<=dn and distance(dw,x)<=width for x,y in pts))
    return result
def main():
    p=argparse.ArgumentParser();p.add_argument('input',type=Path); a=p.parse_args()
    try:print(json.dumps(audit(a.input.read_bytes()),indent=2,allow_nan=False))
    except (ValueError,ArithmeticError,OSError) as e:print(e,file=sys.stderr);return 2
    return 0
if __name__=='__main__':raise SystemExit(main())
