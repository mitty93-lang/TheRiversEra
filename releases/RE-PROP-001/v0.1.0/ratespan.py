#!/usr/bin/env python3
"""Calculate binomial proportion intervals and plan an approximate Wilson precision."""
# SPDX-License-Identifier: MIT
# Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
import argparse
import json
import math
from statistics import NormalDist
import sys

NMAX=100_000_000
EXACT_MAX=10_000


def zscore(confidence):
    if type(confidence) not in (int,float) or not .50<=confidence<=.999:
        raise ValueError("confidence must be a fraction from .50 to .999")
    return NormalDist().inv_cdf((1+confidence)/2)


def validate(k,n,limit):
    if type(k) is not int or type(n) is not int or not 1<=n<=limit or not 0<=k<=n:
        raise ValueError(f"require 0 <= successes <= trials with 1–{limit:,} trials")


def wilson(k,n,confidence):
    validate(k,n,NMAX)
    z=zscore(confidence)
    q=z*z
    p=k/n
    adjustment=1+q/n
    center=(p+q/(2*n))/adjustment
    half=z*math.sqrt(p*(1-p)/n+q/(4*n*n))/adjustment
    return (0 if k==0 else max(0,center-half),1 if k==n else min(1,center+half))


def cdf_short(k,n,p):
    # Start with the upper term and sum backwards using a ratio in log space.
    q=math.log1p(-p)
    lp=math.log(p)
    term=math.lgamma(n+1)-math.lgamma(k+1)-math.lgamma(n-k+1)+k*lp+(n-k)*q
    total=term
    for i in range(k,0,-1):
        term+=math.log(i)-math.log(n-i+1)+q-lp
        hi,lo=(total,term) if total>=term else (term,total)
        total=hi+math.log1p(math.exp(lo-hi))
    return min(1.0,math.exp(total))


def cdf(k,n,p):
    if k<0:return 0.0
    if k>=n or p<=0:return 1.0
    if p>=1:return 0.0
    if k<=n-k-1:return cdf_short(k,n,p)
    q=1-p
    return 1.0 if q==1 else 1-cdf_short(n-k-1,n,q)


def root_cdf(k,n,target):
    lo,hi=0.0,1.0
    for _ in range(60):
        p=(lo+hi)*.5
        if cdf(k,n,p)>target:
            lo=p
        else:
            hi=p
    return (lo+hi)*.5


def exact(k,n,confidence):
    validate(k,n,EXACT_MAX)
    zscore(confidence)
    half_tail=(1-confidence)/2
    return (0 if k==0 else root_cdf(k-1,n,1-half_tail),
            1 if k==n else root_cdf(k,n,half_tail))


def plan(width,confidence):
    if type(width) not in (int,float) or not 0<width<1:
        raise ValueError("full width must be a fraction strictly between 0 and 1")
    z=zscore(confidence)
    # The maximal continuous Wilson width is attained at p-hat=0.5.
    n=max(1,math.ceil(z*z*(1/width**2-1)))
    if n>NMAX:
        raise ValueError("requested precision exceeds implementation limits")
    def worst(m):
        return z/math.sqrt(m+z*z)
    while worst(n)>width:
        n+=1
        if n>NMAX:
            raise ValueError("requested precision exceeds implementation limits")
    while n>1 and worst(n-1)<=width:
        n-=1
    return {"trials":n,"max_width_requested":width,"continuous_worst_width":worst(n),
            "confidence":confidence,"method":"wilson_conservative_at_half"}


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="mode",required=True)
    i=sub.add_parser("interval")
    i.add_argument("successes",type=int)
    i.add_argument("trials",type=int)
    i.add_argument("--confidence",type=float,default=.95)
    i.add_argument("--method",choices=("wilson","exact","both"),default="both")
    q=sub.add_parser("plan")
    q.add_argument("max_full_width",type=float)
    q.add_argument("--confidence",type=float,default=.95)
    a=p.parse_args(argv)
    try:
        if a.mode=="plan":
            out=plan(a.max_full_width,a.confidence)
        else:
            validate(a.successes,a.trials,NMAX)
            methods=("wilson","exact") if a.method=="both" else (a.method,)
            out={"successes":a.successes,"trials":a.trials,"observed_fraction":a.successes/a.trials,
                 "confidence":a.confidence,"two_sided_intervals":{}}
            for m in methods:
                tool=wilson if m=="wilson" else exact
                lo,hi=tool(a.successes,a.trials,a.confidence)
                out["two_sided_intervals"][m]={"lower":lo,"upper":hi,"full_width":hi-lo}
    except (ValueError,OverflowError,ZeroDivisionError) as e:
        print("Rate estimate unavailable:",e,file=sys.stderr)
        return 2
    print(json.dumps(out,indent=2,allow_nan=False))
    return 0


if __name__=="__main__":
    raise SystemExit(main())
