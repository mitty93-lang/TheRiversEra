# SPDX-License-Identifier: MIT
"""CrestSpan, by Adam Joseph Rivers, Synthicsoft Labs LLC."""
import argparse,csv,json
from math import exp,expm1,isfinite,pi,sqrt,tanh
from pathlib import Path

G=9.80665
HEADER=("case","period_s","depth_m")

def solve(period,depth):
    if not (isfinite(period) and isfinite(depth) and 1<=period<=120 and .05<=depth<=10000):
        raise ValueError("period must be 1–120 s and depth 0.05–10000 m")
    omega=2*pi/period
    sigma=omega**2*depth/G
    # Find the unique positive root x=k·depth; x tanh(x) is increasing.
    lo,hi=0.,max(1.,sigma+1.)
    for _ in range(85):
        mid=(lo+hi)/2
        if mid*tanh(mid)<sigma:
            lo=mid
        else:
            hi=mid
    x=(lo+hi)/2
    k=x/depth
    phase=omega/k
    group_ratio=.5*(1+4*x*exp(-2*x)/(-expm1(-4*x)))
    wave=2*pi/k
    shallow=sqrt(G*depth)*period
    deep=G*period**2/(2*pi)
    return {"period_s":period,"depth_m":depth,"depth_over_wavelength":depth/wave,
            "wavenumber_rad_m":k,"wavelength_m":wave,"phase_speed_m_s":phase,
            "group_speed_m_s":group_ratio*phase,"group_to_phase":group_ratio,
            "shallow_limit_wavelength_m":shallow,"deep_limit_wavelength_m":deep,
            "shallow_limit_overestimate_pct":100*(shallow/wave-1),
            "deep_limit_overestimate_pct":100*(deep/wave-1),
            "relative_dispersion_residual":abs(x*tanh(x)/sigma-1)}

def table(reader):
    if reader.fieldnames!=list(HEADER):
        raise ValueError("expected CSV header "+",".join(HEADER))
    ids=set()
    out=[]
    for line,row in enumerate(reader,2):
        try:
            if set(row)!=set(HEADER) or any(row[k] is None for k in HEADER):
                raise ValueError("incorrect number of columns")
            name=row["case"]
            if not name or not name.isprintable() or len(name)>120 or name in ids or len(ids)>=10000:
                raise ValueError("require unique printable case IDs (120 characters, 10000 rows maximum)")
            ids.add(name)
            r=solve(float(row["period_s"]),float(row["depth_m"]))
            out.append({"case":name,**{k:format(v,".12g") for k,v in r.items()}})
        except ValueError as e:
            raise ValueError(f"line {line}: {e}") from e
    if not out:
        raise ValueError("no cases")
    return {"model":"linear surface gravity wave, uniform still water",
            "gravity_m_s2":G,"cases":out}

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("cases",type=Path)
    a=p.parse_args(argv)
    try:
        if a.cases.stat().st_size>2_000_000:
            raise ValueError("input exceeds 2 MB")
        with a.cases.open(encoding="utf-8-sig",newline="") as f:
            out=table(csv.DictReader(f,strict=True))
    except (OSError,ValueError,ArithmeticError,csv.Error) as e:
        p.exit(2,f"crestspan: {e}\n")
    print(json.dumps(out,ensure_ascii=True,indent=2))
    return 0

if __name__=="__main__":
    raise SystemExit(main())
