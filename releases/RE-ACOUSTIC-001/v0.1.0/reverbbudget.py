#!/usr/bin/env python3
"""Band-specific diffuse-room reverberation and single-surface treatment budgeting."""
# SPDX-License-Identifier: MIT
# Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
import argparse,json,math,re,sys
from pathlib import Path

def bounded(x,a,b,label):
    if isinstance(x,bool) or not isinstance(x,(int,float)) or not a<=x<=b:
        raise ValueError(f"{label}: must be finite and in [{a}, {b}]")
    return float(x)

def names(s):
    if not isinstance(s,str) or not re.fullmatch(r"[A-Za-z0-9 _.-]{1,80}",s) or not s.strip():
        raise ValueError("invalid surface name")
    return s

def fields(o,keys,extra=()):
    if not isinstance(o,dict) or not set(keys)<=o.keys()<=set(keys)|set(extra):
        raise ValueError("unexpected or missing fields")

def unique(pairs):
    d={}
    for n,v in pairs:
        if n in d:raise ValueError("duplicate JSON member")
        d[n]=v
    return d

def coefficients(d,bands):
    fields(d,bands)
    return {b:bounded(d[b],0,1,f"absorption {b}") for b in bands}

def rt(v,s,a):
    x=min(1,max(0,a/s))
    # Eyring's zero at perfect absorption is its mathematical limit, not a measured decay.
    return dict(equivalent_absorption_m2=a,mean_absorption=x,
                sabine_seconds=.161*v/a if a>0 else None,
                eyring_seconds=None if x==0 else 0.0 if x==1 else .161*v/(-s*math.log1p(-x)))

def plan(doc):
    fields(doc,("dimensions_m","bands_hz","surfaces"),("treatment",))
    dim=doc["dimensions_m"]
    if not isinstance(dim,list) or len(dim)!=3:raise ValueError("dimensions need [length,width,height]")
    l,w,h=(bounded(x,.1,500,"room dimension") for x in dim)
    v=l*w*h;s=2*(l*w+l*h+w*h)
    b=doc["bands_hz"]
    if not isinstance(b,list) or not 1<=len(b)<=30 or any(type(i) is not int or not 20<=i<=20000 for i in b) or b!=sorted(set(b)):
        raise ValueError("bands must be sorted unique integer hertz")
    bands=list(map(str,b))
    provided=doc["surfaces"]
    expected_area={"floor":l*w,"ceiling":l*w,"wall_l_1":l*h,"wall_l_2":l*h,"wall_w_1":w*h,"wall_w_2":w*h}
    fields(provided,expected_area)
    mats={names(k):coefficients(a,bands) for k,a in provided.items()}
    base={b:math.fsum(expected_area[k]*mats[k][b] for k in mats) for b in bands}
    r=dict(schema_version=1,volume_m3=v,surface_area_m2=s,bands={b:rt(v,s,base[b]) for b in bands})
    if "treatment" not in doc:return r
    t=doc["treatment"]
    fields(t,("surface","available_area_m2","model","target_seconds","new_absorption"))
    k=names(t["surface"])
    if k not in mats:raise ValueError("unknown treatment surface")
    area=bounded(t["available_area_m2"],0,expected_area[k],"treatment area")
    model=t["model"]
    if model not in ("sabine","eyring"):raise ValueError("model must be sabine or eyring")
    targets=t["target_seconds"]
    if not isinstance(targets,dict) or not targets or set(targets)-set(bands):raise ValueError("targets must name model bands")
    new=coefficients(t["new_absorption"],bands)
    gain={b:new[b]-mats[k][b] for b in bands}
    if min(gain.values())<0:raise ValueError("replacement may not reduce absorption in any declared band")
    needed={}; reasons={}
    for b,x in targets.items():
        T=bounded(x,.01,100,"target seconds")
        threshold=.161*v/T
        req=threshold if model=="sabine" else -s*math.expm1(-threshold/s)
        deficit=max(0.0,req-base[b])
        need=0.0 if deficit==0 else deficit/gain[b] if gain[b]>0 else None
        needed[b]=need
        if need is None:reasons[b]="replacement_adds_no_absorption"
        elif need>area:reasons[b]="insufficient_available_area"
    feasible=not reasons
    amount=max(needed.values()) if feasible else area
    r["treatment"]=dict(surface=k,decision_model=model,feasible=feasible,available_area_m2=area,
      required_area_by_target_band_m2=needed,blocking_bands=reasons,evaluated_area_m2=amount,
      evaluation="least_area_meeting_all_targets" if feasible else "best_available_area",
      bands={b:rt(v,s,base[b]+amount*gain[b]) for b in bands})
    return r

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("spec",type=Path)
    a=p.parse_args(argv)
    try:
        with a.spec.open("rb") as f:raw=f.read(1_000_001)
        if len(raw)>1_000_000:raise ValueError("JSON size exceeds 1 MB")
        report=plan(json.loads(raw.decode("utf-8-sig"),object_pairs_hook=unique))
        print(json.dumps(report,sort_keys=True,indent=2,allow_nan=False))
        return 0
    except (ValueError,OSError,RecursionError) as e:
        print(f"reverbbudget: {e}",file=sys.stderr);return 2
if __name__=="__main__":raise SystemExit(main())
