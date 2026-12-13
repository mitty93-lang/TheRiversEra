# SPDX-License-Identifier: MIT
# Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
"""Estimate ideal static taper for a uniform-material Earth tether up to GEO."""
import argparse
import json
import math
from pathlib import Path
import sys

ATTR="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC"
MU=398600.435507e9
R0=6378137.0
PERIOD=86164.09054
OMEGA=2*math.pi/PERIOD
GEO=(MU/(OMEGA**2))**(1/3)
ROOT=Path(__file__).resolve().parent
LN10=math.log(10)

def bounded(value, low, high, name):
    if type(value) not in (int,float) or not low<=value<=high:
        raise ValueError(f"{name} must be within [{low}, {high}]")
    return float(value)

def gravity(r, omega=OMEGA):
    return MU/(r*r)-omega*omega*r

def potential(a,b,omega=OMEGA):
    # Factored differences retain accuracy for small steps near Earth.
    return (b-a)*(MU/a/b - .5*omega**2*(a+b))

def numerical_potential(a,b,omega=OMEGA,steps=4096):
    if type(steps) is not int or not 2<=steps<=200000 or steps%2:
        raise ValueError("Simpson step count must be even, 2 through 200000")
    h=(b-a)/steps
    return h/3*math.fsum((gravity(a,omega),gravity(b,omega),
                    4*math.fsum(gravity(a+i*h,omega) for i in range(1,steps,2)),
                    2*math.fsum(gravity(a+i*h,omega) for i in range(2,steps,2))))

def estimate(density, ultimate, safety, altitude, ratio_limit, samples, rotating=True):
    rho=bounded(density,1,30000,"density_kg_per_m3")
    strength=bounded(ultimate,.001,1000,"nominal_ultimate_gpa")
    factor=bounded(safety,1,100,"safety_factor")
    alt=bounded(altitude,1e-6,(GEO-R0)/1000,"altitude_km")
    cap=bounded(ratio_limit,1.000001,1e250,"taper_limit")
    if type(samples) is not int or not 2<=samples<=1001: raise ValueError("samples must be an integer, 2 through 1001")
    omega=OMEGA if rotating else 0.0
    end=R0+alt*1000
    sigma=strength*1e9/factor
    integral=potential(R0,end,omega)
    check=numerical_potential(R0,end,omega)
    if not math.isclose(integral,check,rel_tol=3e-10,abs_tol=3e-7):
        raise ValueError("analytic and numerical integration disagree")
    logratio=rho/sigma*integral
    curve=[]
    for i in range(samples):
        r=R0+(end-R0)*i/(samples-1)
        curve.append(dict(altitude_km=(r-R0)/1000,effective_acceleration_m_s2=gravity(r,omega),
                          log10_area_ratio=rho/sigma*potential(R0,r,omega)/LN10))
    return dict(schema_version=1,attribution=ATTR,rotating=rotating,anchor_radius_km=R0/1000,
        top_altitude_km=(end-R0)/1000,geostationary_altitude_km=(GEO-R0)/1000,
        density_kg_per_m3=rho,nominal_ultimate_gpa=strength,safety_factor=factor,
        working_stress_gpa=sigma/1e9,specific_working_strength_J_per_kg=sigma/rho,
        integrated_effective_acceleration_J_per_kg=integral,numerical_integral_J_per_kg=check,
        integration_absolute_difference_J_per_kg=abs(check-integral),log10_area_ratio=logratio/LN10,
        area_ratio=math.exp(logratio) if logratio<=math.log(sys.float_info.max) else None,
        taper_limit=cap,passes_taper_limit=logratio<=math.log(cap),
        required_nominal_gpa_for_taper_limit=rho*integral*factor/math.log(cap)/1e9,profile=curve)

def run(args):
    library=json.loads((ROOT/"materials.json").read_text(encoding="utf-8"))
    alt=(GEO-R0)/1000 if args.altitude_km is None else args.altitude_km
    if args.material:
        if args.density is not None or args.strength_gpa is not None:
            raise ValueError("use either a material preset or custom density and strength")
        item=library[args.material]
        names=[args.material]
    elif args.density is not None or args.strength_gpa is not None:
        if args.density is None or args.strength_gpa is None: raise ValueError("custom material needs both density and strength")
        names=["custom"]; item=dict(density_kg_per_m3=args.density,nominal_ultimate_gpa=args.strength_gpa,source=None)
    else:
        names=sorted(library)
    output=[]
    for name in names:
        m=library.get(name) if name!="custom" else item
        result=estimate(m["density_kg_per_m3"],m["nominal_ultimate_gpa"],args.safety_factor,alt,args.taper_limit,args.samples,not args.no_rotation)
        output.append({"material":name,"source":m["source"],**result})
    return {"schema_version":1,"model":"static axial self-weight, equatorial anchor to geostationary altitude or below","results":output}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--material",choices=["toray-t1100g","zylon-hm"])
    p.add_argument("--density",type=float);p.add_argument("--strength-gpa",type=float)
    p.add_argument("--safety-factor",type=float,default=2)
    p.add_argument("--altitude-km",type=float)
    p.add_argument("--samples",type=int,default=9)
    p.add_argument("--taper-limit",type=float,default=1000)
    p.add_argument("--no-rotation",action="store_true",help="counterfactual comparison over the same radial interval")
    try:
        print(json.dumps(run(p.parse_args()),indent=2,allow_nan=False))
    except (ValueError,OSError) as e:
        p.exit(2,f"{ATTR}\nTetherForge: {str(e)!r}\n")

if __name__=="__main__": main()
