"""Exact squared trace-distance contraction of an educational one-qubit channel."""
import argparse,json
from fractions import Fraction as F
from pathlib import Path

def rational(v):
    if type(v) not in (int,str):raise ValueError("integer or rational string required")
    if isinstance(v,str) and len(v)>160:raise ValueError("rational length")
    return F(v)
def solve(d):
    if type(d)is not dict or set(d)!={"state_a","state_b","gamma","ground_weight"}:raise ValueError("two Bloch vectors, gamma and ground_weight required")
    def vector(v):
        if type(v)is not list or len(v)!=3:raise ValueError("three Bloch coordinates required")
        w=list(map(rational,v))
        if sum(x*x for x in w)>1:raise ValueError("outside Bloch ball")
        return w
    a,b=vector(d["state_a"]),vector(d["state_b"]);g,q=rational(d["gamma"]),rational(d["ground_weight"])
    if not 0<=g<=1 or not 0<=q<=1:raise ValueError("channel parameters outside unit interval")
    r=1-g;dx,dy,dz=[x-y for x,y in zip(a,b)]
    transverse=(dx*dx+dy*dy)/4;longitudinal=dz*dz/4
    before=transverse+longitudinal;after=r*transverse+r*r*longitudinal
    if not r*r*before<=after<=r*before:raise ArithmeticError("contraction bound")
    return {"schema":"staterelay.receiver-contraction.v1","gamma":str(g),"ground_weight":str(q),"input_trace_distance_squared":str(before),"output_trace_distance_squared":str(after),"ratio_squared":str(after/before) if before else None,"ratio_squared_bounds":[str(r*r),str(r)],"transverse_contribution":str(r*transverse),"longitudinal_contribution":str(r*r*longitudinal),"scope":"isolated one-qubit channel mathematics; no physical system or communications"}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("worksheet",type=Path);a=p.parse_args()
    try:
        with a.worksheet.open("rb") as f:b=f.read(100001)
        if len(b)>100000:raise ValueError("oversize input")
        print(json.dumps(solve(json.loads(b)),sort_keys=True,indent=2))
    except (ValueError,KeyError,OSError,TypeError,ArithmeticError,RecursionError) as e:p.exit(2,str(e)+"\n")
if __name__=="__main__":main()
