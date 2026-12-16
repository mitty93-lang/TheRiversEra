"""Screen static fixed-geometry tether material choices under one stock limit."""
from itertools import product
from pathlib import Path
import json,sys,runpy
T=runpy.run_path(str(Path(__file__).with_name('tethersegments.py')))
def solve(c):
    if not isinstance(c,dict) or set(c)!={'anchor_tension_n','safety_factor','segments','t1100g_limit_km','maximum_area_m2'}:raise ValueError('unexpected input')
    num=T['num']
    start=num(c['anchor_tension_n'],1,1e9);f=num(c['safety_factor'],1,5);stock=num(c['t1100g_limit_km'],0,40000);area=num(c['maximum_area_m2'],1e-9,1e3)
    rows=c['segments']
    if not isinstance(rows,list) or not 1<=len(rows)<=8:raise ValueError('expected 1–8 ordered fixed-altitude intervals')
    previous=0;cache=[];R=T['R'];geo=(T['GEO']-R)/1000
    mats=sorted(T['MATERIALS'])
    for row in rows:
        if not isinstance(row,list) or len(row)!=2:raise ValueError('expected altitude and entering point load')
        top=num(row[0],0,geo);load=num(row[1],0,1e9)
        if top<=previous:raise ValueError('altitudes must strictly increase')
        a,b=R+1000*previous,R+1000*top
        cache.append((top-previous,load,[(rho/sigma,T['integral'](a,b),T['cell'](a,b,1,rho,sigma,1024),sigma) for m in mats for rho,stress in [T['MATERIALS'][m]] for sigma in [stress/f]]))
        previous=top
    import math
    best=None;eligible=0
    for assignment in product(range(len(mats)),repeat=len(rows)):
        use=sum(L for (L,_,_),i in zip(cache,assignment) if mats[i]=='t1100g')
        if use>stock:continue
        t=start;mass=0;peak=0
        for (_,load,p),i in zip(cache,assignment):
            ratios,I,u,sigma=p[i]
            t+=load;mass+=t*u
            t*=math.exp(ratios*I);peak=max(peak,t/sigma)
        if peak>area:continue
        eligible+=1
        a=(mass,assignment,use,t,peak)
        if best is None or a[:2]<best[:2]:best=a
    if best is None:return dict(feasible=False,eligible_assignments=0)
    m,a,L,t,p=best
    return dict(feasible=True,eligible_assignments=eligible,materials=[mats[i] for i in a],mass_kg=round(m,5),t1100g_length_km=round(L,5),terminal_force_n=round(t,5),peak_area_m2=float(f'{p:.10g}'))
if __name__=='__main__':
    try:
        if len(sys.argv)!=2:raise ValueError('provide JSON file')
        with open(sys.argv[1],'rb') as f:d=f.read(16385)
        if len(d)>16384:raise ValueError('input exceeds 16 KiB')
        print(json.dumps(solve(json.loads(d)),indent=2))
    except (ValueError,TypeError,OSError,RecursionError) as e:print(e,file=sys.stderr);sys.exit(2)
