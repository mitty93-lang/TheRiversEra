"""Exact moments of uniform labeled permutations of educational one-qubit maps."""
import argparse,json
from fractions import Fraction as F
from pathlib import Path
from receiver_contraction import rational
from receiver_order import solve as envelope

def solve(d):
    if type(d)is not dict or type(d.get("channels"))is not list or not 1<=len(d["channels"])<=12:raise ValueError("one to twelve channels required")
    env=envelope(d);ch=d["channels"];z=rational(d["state"][2]);n=len(ch)
    coeff=[]
    for x in ch:
        g=rational(x["gamma"]);q=rational(x["ground_weight"]);coeff.append((1-g,g*(2*q-1)))
    m=[None]*(1<<n);s=[None]*(1<<n);m[0]=z;s[0]=z*z
    for mask in range(1,1<<n):
        a=b=F(0);k=mask.bit_count()
        for i,(r,t) in enumerate(coeff):
            if mask&(1<<i):
                prior=mask^(1<<i)
                a+=r*m[prior]+t;b+=r*r*s[prior]+2*r*t*m[prior]+t*t
        m[mask]=a/k;s[mask]=b/k
    mean=m[-1];var=s[-1]-mean*mean
    if not F(env["min_z"])<=mean<=F(env["max_z"]) or var<0:raise ArithmeticError("moment invariant")
    return {"schema":"staterelay.receiver-order-moments.v1","mean_z":str(mean),"second_moment_z":str(s[-1]),"variance_z":str(var),"mean_pair_trace_distance_squared":str(var/2),"min_z":env["min_z"],"max_z":env["max_z"],"subsets":1<<n,"scope":"educational finite isolated qubit maps; uniform labeled ordering"}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("worksheet",type=Path);a=p.parse_args()
    try:
        with a.worksheet.open("rb") as f:b=f.read(100001)
        if len(b)>100000:raise ValueError("oversize")
        print(json.dumps(solve(json.loads(b)),indent=2,sort_keys=True))
    except (OSError,ValueError,TypeError,KeyError,ArithmeticError,RecursionError) as e:p.exit(2,str(e)+"\n")
if __name__=="__main__":main()
