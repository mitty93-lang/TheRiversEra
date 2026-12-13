"""FlexEigen: civil laboratory cantilever reference.
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path


def number(x,a,b,name):
    if type(x) not in (int,float) or not a<=x<=b:
        raise ValueError(name+': use a finite value in range')
    return float(x)


def obj(x,fs):
    if not isinstance(x,dict) or set(x)!=set(fs.split()):
        raise ValueError('Required fields: '+fs)


def mode_root(n):
    # Obtain the nth root of cosh(z)cos(z)+1=0 without multiplying
    # a large hyperbolic term by a near-zero number.
    a=(n-1)*math.pi;b=n*math.pi
    def f(z):return math.cos(z)+1/math.cosh(z)
    for _ in range(58):
        mid=(a+b)*.5
        if (f(a)<0)==(f(mid)<0):a=mid
        else:b=mid
    return (a+b)*.5


def section(d,scale):
    if not isinstance(d,dict):raise ValueError('Section must be an object')
    kind=d.get('type')
    if kind=='rectangle':
        obj(d,'type width height')
        w=number(d['width'],0.001,2000000,'width')*scale
        h=number(d['height'],0.001,2000000,'height')*scale
        return w*h,w*h**3/12,h
    if kind=='tube':
        obj(d,'type outer_diameter inner_diameter')
        D=number(d['outer_diameter'],.001,2000000,'outer_diameter')*scale
        d=number(d['inner_diameter'],0,2000000,'inner_diameter')*scale
        if not 0<=d<D:raise ValueError('Inner diameter must be less than outer')
        delta=(D-d)*(D+d)
        return math.pi*delta/4,math.pi*delta*(D*D+d*d)/64,D
    raise ValueError('Use a rectangle or circular tube cross-section')


def mode_shape(beta,x):
    # beta is dimensionless and x is normalized to [0,1].
    pi=(math.cosh(beta)+math.cos(beta))/(math.sinh(beta)+math.sin(beta))
    def shape(y):
        z=beta*y
        # Equivalent exponential representation improves cancellation.
        return ((1-pi)*math.exp(z)+(1+pi)*math.exp(-z))/2-math.cos(z)+pi*math.sin(z)
    return shape(x)/shape(1.)


def beam(request):
    obj(request,'length length_unit section young_modulus_gpa density_kg_m3 point_force_n uniform_load_n_m modes sample_positions')
    unit=request['length_unit']
    if unit not in ('mm','m'):raise ValueError('Use mm or m for every geometry coordinate')
    scale=.001 if unit=='mm' else 1.
    L=number(number(request['length'],.001,2000000,'length')*scale,.005,100,'length metres')
    A,I,depth=section(request['section'],scale)
    E=number(request['young_modulus_gpa'],.001,1000,'modulus')*1e9
    density=number(request['density_kg_m3'],.01,50000,'density')
    F=number(request['point_force_n'],-1e9,1e9,'point force')
    q=number(request['uniform_load_n_m'],-1e9,1e9,'uniform load')
    nm=request['modes']
    if type(nm) is not int or not 1<=nm<=6:raise ValueError('Use 1–6 modes')
    query=request['sample_positions']
    if not isinstance(query,list) or len(query)>1000:raise ValueError('Provide at most 1000 sample positions')
    positions=[(number(v,0,1,'normalized sample position')) for v in query]
    if len(positions)!=len(set(positions)):raise ValueError('Sample positions must be distinct')
    rigidity=E*I;mu=density*A
    def disp(x):return (F*x*x*(3*L-x)/6+q*x*x*(6*L*L-4*L*x+x*x)/24)/rigidity
    modes=[]
    for n in range(1,nm+1):
        beta=mode_root(n)
        modes.append(dict(order=n,root=beta,frequency_hz=beta*beta/(2*math.pi*L*L)*math.sqrt(rigidity/mu),
                          normalized_shape=[mode_shape(beta,p) for p in positions]))
    tip=disp(L)
    diagnostic=[]
    if L/depth<12:diagnostic.append('non_slender_geometry')
    if abs(F*L**3/(3*rigidity))+abs(q*L**4/(8*rigidity))>.05*L:diagnostic.append('small_deflection_assumption_at_risk')
    return dict(schema='flexeigen.v1',length_m=L,area_m2=A,second_moment_m4=I,total_mass_kg=mu*L,
                bending_rigidity_nm2=rigidity,geometry_aspect_ratio=L/depth,modes=modes,
                point_force_tip_m=F*L**3/(3*rigidity),uniform_load_tip_m=q*L**4/(8*rigidity),
                combined_tip_m=tip,position_fractions=positions,static_displacement_m=[disp(x*L) for x in positions],
                model_diagnostics=diagnostic)


def unique(q):
    out={}
    for k,v in q:
        if k in out:raise ValueError('Duplicate JSON field')
        out[k]=v
    return out


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('scenario',type=Path); a=ap.parse_args()
    try:
        with a.scenario.open('rb') as f: b=f.read(1_048_577)
        if len(b)>1_048_576:raise ValueError('Input exceeds 1 MiB')
        result=beam(json.loads(b,object_pairs_hook=unique));result['input_sha256']=hashlib.sha256(b).hexdigest()
        print(json.dumps(result,indent=2,allow_nan=False))
    except (ValueError,OSError,OverflowError,ZeroDivisionError,RecursionError) as e:ap.exit(2,'FlexEigen: '+str(e)+'\n')


if __name__=='__main__':main()
