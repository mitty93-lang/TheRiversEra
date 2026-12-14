import argparse,csv,hashlib,io,json,math,re,sys
from datetime import datetime,timezone
from pathlib import Path
ID=re.compile(r'(?:AL|EP|CP)\d{6}')
STATUS={'TD','TS','HU','EX','SD','SS','LO','WV','DB'}
def coord(raw,positive,negative,bound):
    if raw[-1:] not in (positive,negative):raise ValueError('invalid coordinate hemisphere')
    f=float(raw[:-1])
    if not 0<=f<=bound:raise ValueError('invalid coordinate range')
    return f if raw[-1:]==positive else -f
def amount(s):
    v=int(s)
    if v==-999:return None
    if v<=0: raise ValueError('nonpositive wind or pressure')
    return v
def track(raw,storm_id):
    if not ID.fullmatch(storm_id):raise ValueError('invalid HURDAT storm identifier')
    manifest={}; active=None; want=0
    for n,row in enumerate(csv.reader(io.StringIO(raw.decode('ascii'))),1):
        row=[v.strip() for v in row]
        if not any(row):continue
        if ID.fullmatch(row[0]):
            if active and active['seen']!=want: raise ValueError(f'wrong fix count for {active["id"]}')
            if len(row)<3 or row[0] in manifest or not row[1]:raise ValueError(f'invalid storm header line {n}')
            want=int(row[2])
            if want<1:raise ValueError(f'invalid fix count on line {n}')
            active={'id':row[0],'name':row[1],'seen':0,'fixes':[]}
            manifest[row[0]]=active
            continue
        if not active or len(row)<8 or active['seen']>=want:raise ValueError(f'unexpected fix on line {n}')
        active['seen']+=1
        if active['id']!=storm_id:continue
        d,hm,kind,status,lat,lon,wind,press=row[:8]
        timestamp=datetime.strptime(d+hm,'%Y%m%d%H%M').replace(tzinfo=timezone.utc)
        if len(d)!=8 or len(hm)!=4 or status not in STATUS or len(kind)>1:
            raise ValueError(f'invalid timestamp, status or fix flag on line {n}')
        known=active['fixes']
        if known and timestamp<=known[-1]['datetime']:raise ValueError(f'unordered or duplicate fix on line {n}')
        known.append(dict(datetime=timestamp,latitude=coord(lat,'N','S',90),longitude=coord(lon,'E','W',180),
                          event=kind or None,status=status,wind_kt=amount(wind),pressure_hpa=amount(press)))
    if active and active['seen']!=want:raise ValueError(f'wrong fix count for {active["id"]}')
    if storm_id not in manifest:raise ValueError(f'storm not in archive: {storm_id}')
    return manifest[storm_id],len(manifest)
def distance(a,b):
    x,y,z,w=map(math.radians,(a['latitude'],a['longitude'],b['latitude'],b['longitude']))
    h=math.sin((x-z)/2)**2+math.cos(x)*math.cos(z)*math.sin((y-w)/2)**2
    return 12742.0176*math.asin(math.sqrt(max(0,min(1,h))))
def summarize(raw,storm_id):
    s,count=track(raw,storm_id)
    x=s['fixes']; knownwinds=[a['wind_kt'] for a in x if a['wind_kt'] is not None]
    knownpress=[a['pressure_hpa'] for a in x if a['pressure_hpa'] is not None]
    peak=max(knownwinds,default=None)
    def doc(a):
        return dict(a,datetime=a['datetime'].strftime('%Y-%m-%dT%H:%MZ'))
    return dict(storm_id=s['id'],name=s['name'],archive_sha256=hashlib.sha256(raw).hexdigest(),
        archive_storm_count=count,fix_count=s['seen'],first_fix=doc(x[0]),last_fix=doc(x[-1]),peak_wind_kt=peak,
        peak_fixes=[doc(a) for a in x if peak is not None and a['wind_kt']==peak],
        minimum_pressure_hpa=min(knownpress,default=None),missing_wind_fixes=len(x)-len(knownwinds),missing_pressure_fixes=len(x)-len(knownpress),
        marked_landfalls=[doc(a) for a in x if a['event']=='L'],approx_track_km=round(sum(distance(a,b) for a,b in zip(x,x[1:])),3))
def main():
    p=argparse.ArgumentParser(description='Audit and summarize an archived NOAA HURDAT2 storm track.')
    p.add_argument('archive',type=Path); p.add_argument('storm')
    a=p.parse_args()
    try:print(json.dumps(summarize(a.archive.read_bytes(),a.storm),indent=2))
    except (ValueError,OSError,UnicodeError) as e:print(e,file=sys.stderr);return 2
    return 0
if __name__=='__main__':raise SystemExit(main())
