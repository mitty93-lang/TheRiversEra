# SPDX-License-Identifier: MIT
"""PlanckBands, by Adam Joseph Rivers, Synthicsoft Labs LLC."""
import argparse,csv,json
from math import ceil,exp,expm1,fsum,isfinite,pi
from pathlib import Path

H=6.62607015e-34
C=299792458.
K=1.380649e-23
C2=H*C/K
SIGMA=2*pi**5*K**4/(15*H**3*C**2)
NORM=pi**4/15
XMAX=80.
HEADER=("case","temperature_K","low_um","high_um")
# Positive abscissae and weights for eight-point Gauss–Legendre quadrature.
GAUSS=((.1834346424956498,.3626837833783620),(.5255324099163290,.3137066458778873),
       (.7966664774136267,.2223810344533745),(.9602898564975363,.1012285362903763))

def wien_root():
    lo,hi=4.,6.
    for _ in range(64):
        x=(lo+hi)/2
        if 5*(-expm1(-x))>x:
            lo=x
        else:
            hi=x
    return (lo+hi)/2

WIEN=C2/wien_root()

def density(x):
    return x**3/expm1(x) if x else 0.

def quadrature(a,b):
    a,b=min(a,XMAX),min(b,XMAX)
    if a==b:
        return 0.
    n=max(1,ceil((b-a)*2))
    width=(b-a)/n
    half=width/2
    return half*fsum(w*(density(m-half*x)+density(m+half*x))
                     for i in range(n) for m in (a+(i+.5)*width,) for x,w in GAUSS)

def model(temp,low,high):
    if not all(map(isfinite,(temp,low,high))) or not (1000<=temp<=100000 and .001<=low<high<=1000):
        raise ValueError("require temperature 1000–100000 K and 0.001 <= low < high <= 1000 µm")
    a,b=C2/(temp*high*1e-6),C2/(temp*low*1e-6)
    fraction=quadrature(a,b)/NORM
    total=SIGMA*temp**4
    return {"temperature_K":temp,"low_um":low,"high_um":high,"wavelength_peak_um":WIEN/temp*1e6,
            "fraction_of_radiant_power":fraction,"percent_of_radiant_power":100*fraction,
            "ideal_surface_total_W_m2":total,"ideal_surface_band_W_m2":total*fraction}

def table(reader):
    if reader.fieldnames!=list(HEADER):
        raise ValueError("expected CSV header "+",".join(HEADER))
    ids=set()
    out=[]
    for line,row in enumerate(reader,2):
        try:
            if set(row)!=set(HEADER) or any(row[k] is None for k in HEADER):
                raise ValueError("incorrect number of fields")
            name=row["case"]
            if not name or not name.isprintable() or len(name)>120 or name in ids or len(ids)>=2000:
                raise ValueError("require unique printable case IDs (120 characters, 2000 rows maximum)")
            ids.add(name)
            r=model(*(float(row[k]) for k in HEADER[1:]))
            out.append({"case":name,**{k:format(v,".12g") for k,v in r.items()}})
        except ValueError as e:
            raise ValueError(f"line {line}: {e}") from e
    if not out:
        raise ValueError("no cases")
    return {"model":"ideal blackbody, wavelength bands, unit emissivity",
            "dimensionless_shortwave_cutoff":XMAX,"cases":out}

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("bands",type=Path)
    a=p.parse_args(argv)
    try:
        if a.bands.stat().st_size>2_000_000:
            raise ValueError("input exceeds 2 MB")
        with a.bands.open(encoding="utf-8-sig",newline="") as f:
            out=table(csv.DictReader(f,strict=True))
    except (OSError,ValueError,ArithmeticError,csv.Error) as e:
        p.exit(2,f"planckbands: {e}\n")
    print(json.dumps(out,ensure_ascii=True,indent=2))
    return 0
if __name__=="__main__":
    raise SystemExit(main())
