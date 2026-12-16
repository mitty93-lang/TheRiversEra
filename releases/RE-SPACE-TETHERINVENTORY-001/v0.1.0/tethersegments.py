"""Compare ideal static segmented Earth tether designs and interface loads."""
import argparse,json,math
from pathlib import Path

MU=398600.435507e9
OMEGA=math.tau/86164.09054
R=6378137.0
GEO=(MU/OMEGA**2)**(1/3)
MATERIALS={'t1100g':(1790,7e9),'zylon-hm':(1560,5.8e9)}

def num(x,lo,hi):
    if type(x) not in (int,float) or not lo<=x<=hi:
        raise ValueError('numeric value outside documented bounds')
    return float(x)

def integral(a,b):
    return (b-a)*(MU/(a*b)-OMEGA**2*(a+b)/2)

def cell(r0,r1,t,rho,sigma,n):
    h=(r1-r0)/n
    terms=[(1 if i in (0,n) else (4 if i%2 else 2))*math.exp(rho/sigma*integral(r0,r0+i*h)) for i in range(n+1)]
    return rho*t/sigma*h/3*math.fsum(terms)

def model(segments,anchor_n,factor):
    a=R;t=anchor_n;rows=[]
    for seg in segments:
        if not isinstance(seg,dict) or set(seg)!={'top_altitude_km','material','entry_payload_n'}:
            raise ValueError('segment fields must be top_altitude_km, material, entry_payload_n')
        b=R+1000*num(seg['top_altitude_km'],0,(GEO-R)/1000)
        if not a<b<=GEO+1e-7:raise ValueError('segment tops must increase and cannot exceed GEO')
        material=seg['material']
        if not isinstance(material,str) or material not in MATERIALS:raise ValueError('unknown material')
        rho,stress=MATERIALS[material];sigma=stress/factor
        jump=num(seg['entry_payload_n'],0,1e9);start=t+jump
        exponent=rho/sigma*integral(a,b)
        end=start*math.exp(exponent)
        coarse=cell(a,b,start,rho,sigma,512)
        mass=cell(a,b,start,rho,sigma,1024)
        rows.append(dict(material=material,base_altitude_km=(a-R)/1000,top_altitude_km=(b-R)/1000,
          lower_side_tension_n=t,entry_payload_n=jump,base_tension_n=start,top_tension_n=end,
          allowable_pa=sigma,base_area_m2=start/sigma,top_area_m2=end/sigma,
          mass_kg=mass,quadrature_relative_change=round(abs(mass-coarse)/mass,10)))
        t=end;a=b
    return dict(safety_factor=factor,segments=rows,tether_mass_kg=math.fsum(r['mass_kg'] for r in rows),top_tension_n=t)

def solve(x):
    if not isinstance(x,dict) or set(x)!={'anchor_tension_n','safety_factors','segments'}:raise ValueError('expected anchor_tension_n, safety_factors, segments')
    a=num(x['anchor_tension_n'],1,1e9);f=x['safety_factors'];s=x['segments']
    if not isinstance(f,list) or not isinstance(s,list) or not 1<=len(f)<=12 or not 1<=len(s)<=16:raise ValueError('expected 1–12 factors and 1–16 segments')
    return dict(geo_altitude_km=(GEO-R)/1000,anchor_tension_n=a,scenarios=[model(s,a,num(m,1,5)) for m in f])
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('input',type=Path);a=p.parse_args()
    try:
        with a.input.open('rb') as f:raw=f.read(16385)
        if len(raw)>16384:raise ValueError('input exceeds 16 KiB')
        r=solve(json.loads(raw))
    except (OSError,ValueError,RecursionError) as e:p.exit(2,f'tethersegments: {e}\n')
    # Stable decade-scale output roundoff across binary64 platforms.
    def rounded(v):
        if isinstance(v,float):return float(f'{v:.11g}')
        if isinstance(v,dict):return {k:rounded(x) for k,x in v.items()}
        if isinstance(v,list):return list(map(rounded,v))
        return v
    print(json.dumps(rounded(r),indent=2,allow_nan=False))
if __name__=='__main__':main()
