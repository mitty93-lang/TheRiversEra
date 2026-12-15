"""Evaluate point-load sensitivities for a piecewise constant static equality model."""
import argparse,json,math
from pathlib import Path

def number(x,lo,hi):
    if type(x) not in (int,float) or not lo<=x<=hi: raise ValueError('input outside bounded study profile')
    return float(x)
def solve(cfg):
    if not isinstance(cfg,dict) or set(cfg)!={'anchor_n','segments','loads'}:raise ValueError('expected anchor_n, segments and loads')
    base=number(cfg['anchor_n'],0,1e9);raw=cfg['segments'];loads=cfg['loads']
    if not isinstance(raw,list) or not 1<=len(raw)<=32 or not isinstance(loads,list) or len(loads)>64:raise ValueError('expected 1–32 segments and up to 64 loads')
    seg=[];a=0
    for row in raw:
        if not isinstance(row,list) or len(row)!=4:raise ValueError('segment must be [end_m, density, allowable_pa, acceleration]')
        b,rho,sigma,g=(number(v,*rng) for v,rng in zip(row,[(0,1e8),(1,30000),(1e6,1e12),(-30,30)]))
        if b<=a:raise ValueError('segment ends must increase')
        seg.append((a,b,rho/sigma,g));a=b
    if sum(abs((b-a)*k*g) for a,b,k,g in seg)>100:raise ValueError('integrated stress exponent outside numeric profile')
    def green(x):
        gain=1.;mass=0.
        for a,b,k,g in seg:
            length=b-max(x,a)
            if length<=0:continue
            e=k*g*length;grow=math.exp(e)
            mass+=gain*k*length*(math.expm1(e)/e if e else 1.)
            gain*=grow
        return gain,mass
    def row(x,p):
        t,m=green(x)
        return dict(location_m=x,force_n=p,terminal_n_per_n=t,mass_kg_per_n=m,
                    terminal_contribution_n=p*t,mass_contribution_kg=p*m)
    linked=[]
    for item in loads:
        if not isinstance(item,list) or len(item)!=2:raise ValueError('load must be [location_m, force_n]')
        linked.append(row(number(item[0],0,a),number(item[1],0,1e9)))
    anchor=row(0.,base);parts=[anchor]+linked
    return dict(anchor=anchor,loads=linked,terminal_n=math.fsum(x['terminal_contribution_n'] for x in parts),
                modeled_mass_kg=math.fsum(x['mass_contribution_kg'] for x in parts),
                nonnegative_acceleration=all(g>=0 for a,b,k,g in seg))

def main():
    cli=argparse.ArgumentParser(description=__doc__);cli.add_argument('input',type=Path);a=cli.parse_args()
    try:
        with a.input.open('rb') as f:raw=f.read(32769)
        if len(raw)>32768:raise ValueError('input exceeds 32 KiB')
        data=solve(json.loads(raw))
    except (OSError,ValueError,RecursionError) as e:cli.exit(2,f'tetherinfluence: {e}\n')
    def norm(v):
        if isinstance(v,float):return float(f'{v:.11g}')
        if isinstance(v,dict):return {k:norm(x) for k,x in v.items()}
        if isinstance(v,list):return list(map(norm,v))
        return v
    print(json.dumps(norm(data),indent=2))
if __name__=='__main__':main()
