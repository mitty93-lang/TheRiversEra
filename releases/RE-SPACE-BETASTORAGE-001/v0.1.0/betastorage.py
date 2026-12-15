"""Sweep canonical circular-orbit energy feasibility under bounded storage."""
import argparse,json,math,runpy
from pathlib import Path
storage=runpy.run_path(str(Path(__file__).with_name('_eclipsebuffer.py')))['solve']
GM=398600.435507e9
R=6378137
def geometry(h,beta):
    if type(h) not in (int,float) or not 150<=h<=2000 or type(beta) not in (int,float) or not -90<=beta<=90:
        raise ValueError('expected altitude 150–2000 km and beta −90 to +90 degrees')
    r=R+1000*h
    p=math.tau*math.sqrt(r**3/GM)
    b=abs(math.radians(beta));limit=math.asin(R/r)
    alpha=math.acos(min(1,math.sqrt(1-(R/r)**2)/math.cos(b))) if b<limit else 0
    eclipse=p*alpha/math.pi
    return p,eclipse,math.degrees(limit)
def solve(x):
    if not isinstance(x,dict) or set(x)!={'cases','sunlit_w','storage'}:raise ValueError('expected cases, sunlit_w and storage')
    cases=x['cases'];st=x['storage']
    if not isinstance(cases,list) or not 1<=len(cases)<=24 or not isinstance(st,dict) or 'segments' in st:raise ValueError('expected 1–24 cases and storage settings without segments')
    out=[]
    for case in cases:
        if not isinstance(case,list) or len(case)!=2:raise ValueError('expected [altitude_km,beta_deg]')
        p,e,crit=geometry(*case)
        # Round total to nearest ms and bias the partition toward shadow.
        em=math.ceil(e*1000);pm=round(p*1000);sm=pm-em
        seg=[[f'{sm}/1000',x['sunlit_w']]]+([[f'{em}/1000',0]] if em else [])
        result=storage(dict(st,segments=seg))
        out.append(dict(altitude_km=case[0],beta_deg=case[1],critical_beta_deg=round(crit,7),
                        period_ms=pm,shadow_ms=em,sunlight_ms=sm,continuous_sun=not em,**result))
    return dict(cases=out)
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('input',type=Path);a=p.parse_args()
    try:
        with a.input.open('rb') as f:raw=f.read(16385)
        if len(raw)>16384:raise ValueError('input exceeds 16 KiB')
        r=solve(json.loads(raw))
    except (OSError,ValueError,RecursionError) as e:p.exit(2,f'betastorage: {e}\n')
    print(json.dumps(r,indent=2))
if __name__=='__main__':main()
