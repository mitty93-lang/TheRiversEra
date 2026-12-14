"""Convert WGS 84 3D coordinate encodings or audit paired GNSS exports."""
import argparse,csv,hashlib,io,json,math,re
from pathlib import Path

A=6378137.0
F=1/298.257223563
B=A*(1-F)
E2=F*(2-F)
G=["latitude_deg","longitude_deg","ellipsoidal_height_m"]
C=["x_m","y_m","z_m"]

def number(s):
    if not re.fullmatch(r"[+-]?(?:[0-9]{1,15}(?:\.[0-9]{1,15})?|\.[0-9]{1,15})(?:[eE][+-]?[0-9]{1,2})?",s):
        raise ValueError("expected bounded finite decimal coordinate")
    v=float(s)
    if not math.isfinite(v): raise ValueError("nonfinite coordinate")
    return v

def fwd(lat,lon,h):
    if not (-90<=lat<=90 and -180<=lon<=180 and -20000<=h<=100000000):
        raise ValueError("geographic coordinates outside supported domain")
    p,l=map(math.radians,(lat,lon)); s,c=math.sin(p),math.cos(p)
    n=A/math.sqrt(1-E2*s*s)
    return [(n+h)*c*math.cos(l),(n+h)*c*math.sin(l),(n*(1-E2)+h)*s]

def inverse(x,y,z):
    radius=math.hypot(x,y,z)
    if not B-20000<=radius<=A+100000000:
        raise ValueError("Cartesian radius outside supported survey domain")
    p=math.hypot(x,y)
    if p<1e-8:
        return [math.copysign(90,z),None,abs(z)-B]
    angle=math.atan2(z,p*(1-E2))
    for _ in range(30):
        s=math.sin(angle)
        n=A/math.sqrt(1-E2*s*s)
        next_angle=math.atan2(z+E2*n*s,p)
        if abs(next_angle-angle)<1e-14:
            angle=next_angle;break
        angle=next_angle
    else: raise ValueError("inverse latitude did not converge")
    s,c=math.sin(angle),math.cos(angle)
    h=p*c+z*s-A*math.sqrt(1-E2*s*s)
    if not -20000.00000005<=h<=100000000.00000005: raise ValueError("ellipsoidal height outside supported domain")
    return [math.degrees(angle),math.degrees(math.atan2(y,x)),h]

def diagnostic(geo,reported,expected,error,tol):
    tests={}
    if abs(geo[1])<=90:
        tests["geographic-angle-columns-swapped"]=math.dist(fwd(geo[1],geo[0],geo[2]),reported)
    tests.update({"cartesian-values-in-kilometers":math.dist(expected,[x*1000 for x in reported]),
        "cartesian-X-Y-columns-swapped":math.dist(expected,[reported[1],reported[0],reported[2]])})
    return sorted(k for k,e in tests.items() if e<=tol and e<error/10)

def run(path,mode,tol):
    if not 0.000001<=tol<=1000: raise ValueError("tolerance must be 0.000001–1000 m")
    with Path(path).open("rb") as f: raw=f.read(8_000_001)
    if len(raw)>8_000_000: raise ValueError("CSV exceeds 8 MB")
    rs=csv.DictReader(io.StringIO(raw.decode("utf-8-sig"),newline=""),strict=True)
    keys={"forward":G,"inverse":C,"audit":G+C}[mode]
    if rs.fieldnames is None or len(rs.fieldnames)!=len(keys)+1 or set(rs.fieldnames)!={"id",*keys}:
        raise ValueError("unexpected fields; coordinates must explicitly include units")
    out=[]; seen=set()
    for r in rs:
        if None in r or any(v is None for v in r.values()): raise ValueError("malformed CSV row")
        k=r["id"]
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,79}",k) or k in seen: raise ValueError("invalid or duplicate point ID")
        seen.add(k)
        if len(seen)>50000: raise ValueError("too many points")
        try:
            g=[number(r[x]) for x in G] if mode!="inverse" else None
            a=[number(r[x]) for x in C] if mode!="forward" else None
            if mode=="forward": out.append({"id":k,"status":"converted","xyz_m":fwd(*g)});continue
            if mode=="inverse": out.append({"id":k,"status":"converted","geographic_deg_m":inverse(*a)});continue
            e=fwd(*g); error=math.dist(e,a)
            out.append({"id":k,"status":"match" if error<=tol else "mismatch","reported_xyz_m":a,
              "expected_xyz_m":e,"residual_xyz_m":[actual-exp for actual,exp in zip(a,e)],
              "residual_norm_m":error,"verified_alternative_patterns":[] if error<=tol else diagnostic(g,a,e,error,tol)})
        except ValueError as err:
            out.append({"id":k,"status":"invalid-point","detail":str(err)})
    if not out: raise ValueError("no points")
    return {"schema":"frameaudit/1","geographic_crs":"EPSG:4979","xyz_crs":"EPSG:4978","input_sha256":hashlib.sha256(raw).hexdigest(),
           "mode":mode,"tolerance_m":tol,"points":out,"review_count":sum(x["status"] not in {"converted","match"} for x in out)}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode",choices=["forward","inverse","audit"]);p.add_argument("input")
    p.add_argument("--tolerance-m",default="0.02");p.add_argument("--strict",action="store_true")
    args=p.parse_args()
    try: r=run(args.input,args.mode,number(args.tolerance_m))
    except (ValueError,OSError,csv.Error) as e:p.error(str(e))
    print(json.dumps(r,sort_keys=True,indent=2,allow_nan=False))
    return int(args.strict and r["review_count"]>0)

if __name__=="__main__": raise SystemExit(main())
