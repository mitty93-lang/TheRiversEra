"""Exact probability mass function for finite uniformly ordered textbook qubit maps."""
import argparse,json,math
from collections import Counter
from fractions import Fraction as F
from pathlib import Path
from receiver_contraction import rational
from receiver_order_moments import solve as moments
def solve(d):
    if type(d)is not dict or set(d)!={"state","channels","threshold_z"} or type(d["channels"])is not list or not 1<=len(d["channels"])<=8:raise ValueError("one to eight isolated channels and threshold required")
    z0=rational(d["state"][2]);threshold=rational(d["threshold_z"])
    if not -1<=threshold<=1:raise ValueError("threshold outside coordinate range")
    base={"state":d["state"],"channels":d["channels"]};m=moments(base);n=len(d["channels"])
    ch=[]
    for x in d["channels"]:
        g=rational(x["gamma"]);q=rational(x["ground_weight"]);ch.append((1-g,g*(2*q-1)))
    dist=[None]*(1<<n);dist[0]=Counter({z0:1});work=0
    for mask in range(1,1<<n):
        c=Counter()
        for i,(r,t) in enumerate(ch):
            if mask&(1<<i):
                for v,f in dist[mask^(1<<i)].items():
                    c[r*v+t]+=f;work+=1
                    if work>2_000_000:raise ValueError("work limit")
        if sum(c.values())!=math.factorial(mask.bit_count()):raise ArithmeticError("mass mismatch")
        dist[mask]=c
    c=dist[-1];total=math.factorial(n);mean=sum(x*f for x,f in c.items())/total;second=sum(x*x*f for x,f in c.items())/total
    if mean!=F(m["mean_z"]) or second!=F(m["second_moment_z"]):raise ArithmeticError("moment mismatch")
    return {"schema":"staterelay.receiver-order-law.v1","labeled_orders":total,"distinct_coordinates":len(c),"outcomes":[{"z":str(v),"orders":f,"probability":str(F(f,total))} for v,f in sorted(c.items())],"threshold_z":str(threshold),"probability_at_or_above":str(F(sum(f for v,f in c.items() if v>=threshold),total)),"mean_z":str(mean),"variance_z":str(second-mean*mean),"scope":"isolated textbook qubit mathematical order permutations"}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("worksheet",type=Path);a=p.parse_args()
    try:
        with a.worksheet.open("rb") as f:b=f.read(100001)
        if len(b)>100000:raise ValueError("oversize")
        print(json.dumps(solve(json.loads(b)),indent=2,sort_keys=True))
    except (OSError,ValueError,TypeError,KeyError,ArithmeticError,RecursionError) as e:p.exit(2,str(e)+"\n")
if __name__=="__main__":main()
