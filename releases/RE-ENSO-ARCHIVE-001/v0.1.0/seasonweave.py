import argparse,hashlib,json,sys
from decimal import Decimal,InvalidOperation
from pathlib import Path
SEAS='DJF JFM FMA MAM AMJ MJJ JJA JAS ASO SON OND NDJ'.split()
def runs(raw):
    rows=raw.decode('ascii').splitlines()
    if not rows or rows[0].split()!=['SEAS','YR','TOTAL','ANOM']:raise ValueError('expected NOAA ONI table')
    values=[]
    for i,line in enumerate(rows[1:],2):
        if not line.strip():continue
        p=line.split()
        if len(p)!=4 or p[0] not in SEAS:raise ValueError(f'bad ONI row {i}')
        y=int(p[1]);temperature,anomaly=map(Decimal,p[2:])
        if not (1900<=y<=2200 and temperature.is_finite() and anomaly.is_finite() and -20<=anomaly<=20):
            raise ValueError(f'invalid reference values: line {i}')
        ordinal=y*12+SEAS.index(p[0])
        if values and ordinal!=values[-1][0]+1:raise ValueError(f'missing, duplicate or unordered season at line {i}')
        values.append((ordinal,str(y)+' '+p[0],anomaly,1 if anomaly>=Decimal('.5') else -1 if anomaly<=Decimal('-.5') else 0))
    if not values:raise ValueError('no seasons')
    from itertools import groupby
    episodes=[]
    for k,g in groupby(values,key=lambda r:r[3]):
        rows=list(g)
        if not k or len(rows)<5:continue
        episodes.append(dict(kind='warm' if k>0 else 'cold',start=rows[0][1],end=rows[-1][1],seasons=len(rows),
            peak_c=str(max(r[2] for r in rows) if k>0 else min(r[2] for r in rows)),
            touches_start=rows[0]==values[0],touches_end=rows[-1]==values[-1]))
    return dict(input_sha256=hashlib.sha256(raw).hexdigest(),season_count=len(values),episodes=episodes)
def main():
    p=argparse.ArgumentParser(description='Reconstruct historical overlapping NOAA ONI seasons from a complete local sequence.')
    p.add_argument('source',type=Path);a=p.parse_args()
    try:print(json.dumps(runs(a.source.read_bytes()),indent=2))
    except (ValueError,InvalidOperation,OSError) as e:print(e,file=sys.stderr);return 2
    return 0
if __name__=='__main__':raise SystemExit(main())
