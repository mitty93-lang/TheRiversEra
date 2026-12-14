import argparse, hashlib, json, math, sys
from pathlib import Path

def parse(data):
    seen=set()
    for n,row in enumerate(data.decode('utf-8').splitlines(),1):
        if not row.strip() or row.startswith('#'): continue
        try:
            if len(row)<88 or any(row[i]!=' ' for i in (11,20,30,37,40,71,76,81)):
                raise ValueError("invalid fixed width")
            key,lat,lon,elev,state,name,start,end,count=(row[a:b].strip() for a,b in ((0,11),(12,20),(21,30),(31,37),(38,40),(41,71),(72,76),(77,81),(82,88)))
            if not any((key,lat,lon,elev,state,name)) and all(v.isascii() and v.isdigit() for v in (start,end,count)):
                yield None
                continue
            lat,lon,elev=float(lat),float(lon),float(elev)
            start,end,count=int(start),int(end),int(count)
            if not (len(key)==11 and key.isalnum() and key not in seen and name and math.isfinite(elev) and 1800<=start<=end<=9999 and count>0):
                raise ValueError("invalid or duplicate station")
            mobile=(lat,lon)==(-98.8888,-998.8888)
            if not mobile and not (-90<=lat<=90 and -180<=lon<=180):
                raise ValueError("invalid station coordinates")
            seen.add(key)
            yield dict(id=key,name=name,state=state or None,latitude=None if mobile else lat,longitude=None if mobile else lon,
                mobile=mobile,elevation_m=None if elev in (-999.9,-998.8) else elev,first_year=start,last_year=end,soundings=count)
        except ValueError as exc:
            raise ValueError(f"line {n}: {exc}") from exc

def dist(a,b,c,d):
    a,b,c,d=map(math.radians,(a,b,c,d))
    h=math.sin((c-a)/2)**2+math.cos(a)*math.cos(c)*math.sin((d-b)/2)**2
    return 12742.0176*math.asin(math.sqrt(max(0.,min(1.,h))))

def query(data,lat,lon,start,end,radius=500,limit=20):
    if not (-90<=lat<=90 and -180<=lon<=180 and 1800<=start<=end<=9999 and 0<=radius<=21000 and 1<=limit<=1000):
        raise ValueError("invalid query bounds")
    total=mobile=temporal=orphans=0
    matches=[]
    for row in parse(data):
        if row is None:
            orphans+=1
            continue
        total+=1
        if row['mobile']:
            mobile+=1
            continue
        if not row['first_year']<=start<=end<=row['last_year']: continue
        temporal+=1
        km=dist(lat,lon,row['latitude'],row['longitude'])
        if km<=radius: matches.append((km,row['id'],row))
    if not total: raise ValueError("empty station inventory")
    return {'inventory_sha256':hashlib.sha256(data).hexdigest(),'station_count':total,'unidentified_summary_rows':orphans,'mobile_excluded':mobile,'fixed_era_matches':temporal,
        'within_radius':len(matches),'requested':dict(latitude=lat,longitude=lon,start=start,end=end,radius_km=radius,limit=limit),
        'stations':[dict(row,distance_km=round(km,6)) for km,_,row in sorted(matches)[:limit]]}

def main():
    parser=argparse.ArgumentParser(description="Find candidate historical radiosonde metadata records in a saved NOAA IGRA inventory.")
    parser.add_argument('inventory',type=Path)
    for key,t in (('lat',float),('lon',float),('start',int),('end',int)): parser.add_argument(key,type=t)
    parser.add_argument('--radius',type=float,default=500); parser.add_argument('--limit',type=int,default=20)
    a=parser.parse_args()
    try: print(json.dumps(query(a.inventory.read_bytes(),a.lat,a.lon,a.start,a.end,a.radius,a.limit),indent=2,allow_nan=False))
    except (ValueError,OSError) as err: print(err,file=sys.stderr); return 2
    return 0
if __name__=='__main__': raise SystemExit(main())
