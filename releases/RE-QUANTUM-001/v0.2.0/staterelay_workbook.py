"""StateRelay integrated textbook simulation and finite exact channel worksheet."""
import argparse,json,re,hashlib
from pathlib import Path
from fractions import Fraction as F
from staterelay import simulate
from receiver_contraction import solve as contraction
from receiver_composition import solve as composition
from receiver_order import solve as envelope
from receiver_order_moments import solve as moments
from receiver_order_law import solve as law
CREDIT="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC"
def number(v):
    if type(v) not in (int,str) or len(str(v))>9 or not re.fullmatch(r"[+-]?\d+(?:/\d+|\.\d+)?",str(v)):raise ValueError("bounded exact numeric values required")
    return F(v)
def vec(v,n):
    if type(v)is not list or len(v)!=n:raise ValueError("invalid coordinate vector")
    return [number(x) for x in v]
def solve(d):
    if type(d)is not dict or set(d)!={"teleportation","channel_study"}:raise ValueError("teleportation and separate channel study required")
    t=d["teleportation"];s=d["channel_study"]
    if type(t)is not dict or set(t)!={"alpha","beta","noise"} or type(s)is not dict or set(s)!={"state","comparison_state","channels","threshold_z"}:raise ValueError("invalid worksheet sections")
    a,b=vec(t["alpha"],2),vec(t["beta"],2);n=number(t["noise"])
    if not 0<=n<=1:raise ValueError("noise outside unit interval")
    x=simulate(complex(float(a[0]),float(a[1])),complex(float(b[0]),float(b[1])),float(n))
    vec(s["state"],3);vec(s["comparison_state"],3);number(s["threshold_z"])
    if type(s["channels"])is not list or not 1<=len(s["channels"])<=8:raise ValueError("finite channel study requires 1–8 channels")
    for c in s["channels"]:
        if type(c)is not dict or set(c)!={"gamma","ground_weight"}:raise ValueError("invalid channel")
        number(c["gamma"]);number(c["ground_weight"])
    w={"state":s["state"],"channels":s["channels"]};co=composition(w);env=envelope(w);mom=moments(w);dist=law({**w,"threshold_z":s["threshold_z"]})
    effective={"gamma":co["effective_gamma"],"ground_weight":co["effective_ground_weight"] or "0"}
    pair=contraction({"state_a":s["state"],"state_b":s["comparison_state"],**effective})
    if F(co["output_z"])<F(env["min_z"]) or F(co["output_z"])>F(env["max_z"]) or mom["mean_z"]!=dist["mean_z"] or mom["variance_z"]!=dist["variance_z"] or pair["ratio_squared_bounds"]!=co["pairwise_ratio_squared_bounds"]:raise ArithmeticError("integrated independent consistency mismatch")
    return {"schema":"staterelay.workbook.v2","credit":CREDIT,"teleportation_simulation":x,"separate_channel_study":{"composition":co,"effective_pair_contraction":pair,"order_envelope":env,"order_moments":mom,"order_probability":dist},"scope":"educational isolated mathematical simulations only; no physical devices or communication"}
def unique(pairs):
    d={}
    for k,v in pairs:
        if k in d:raise ValueError("duplicate field")
        d[k]=v
    return d
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("worksheet",type=Path);a=p.parse_args()
    try:
        with a.worksheet.open("rb") as f:b=f.read(100001)
        if len(b)>100000:raise ValueError("input limit")
        r=solve(json.loads(b,object_pairs_hook=unique));r["input_sha256"]=hashlib.sha256(b).hexdigest();print(json.dumps(r,indent=2,sort_keys=True,allow_nan=False));return 0
    except (ValueError,TypeError,KeyError,OSError,ArithmeticError,RecursionError) as e:p.exit(2,str(e)+"\n")
if __name__=="__main__":raise SystemExit(main())
