"""Educational exact same-axis one-qubit relaxation channel composition."""
import argparse,json
from pathlib import Path
from receiver_contraction import rational
def solve(d):
    if type(d)is not dict or set(d)!={"state","channels"}:raise ValueError("state and channels required")
    v=d["state"]
    if type(v)is not list or len(v)!=3:raise ValueError("three coordinates required")
    x,y,z=map(rational,v)
    if x*x+y*y+z*z>1:raise ValueError("outside Bloch ball")
    ch=d["channels"]
    if type(ch)is not list or not 1<=len(ch)<=32:raise ValueError("channel count limit")
    params=[]
    for a in ch:
        if type(a)is not dict or set(a)!={"gamma","ground_weight"}:raise ValueError("invalid channel")
        g,q=map(rational,(a["gamma"],a["ground_weight"]))
        if not 0<=g<=1 or not 0<=q<=1:raise ValueError("invalid probability")
        params.append((1-g,g*(2*q-1)))
    from fractions import Fraction as F
    def compose(p):
        r=F(1);t=F(0)
        for a,b in p:r,t=a*r,a*t+b
        return r,t
    r,t=compose(params);rr,tr=compose(params[::-1])
    if r!=rr or abs(t)>1-r:raise ArithmeticError("composition bounds")
    oz=r*z+t;rev=r*z+tr;xy2=r*(x*x+y*y);purity=(1+xy2+oz*oz)/2
    if purity>1 or purity<F(1,2):raise ArithmeticError("physicality bound")
    return {"schema":"staterelay.receiver-composition.v1","effective_gamma":str(1-r),"effective_ground_weight":str((1+t/(1-r))/2) if r!=1 else None,
      "transverse_scale_squared":str(r),"longitudinal_scale":str(r),"offset":str(t),"output_z":str(oz),"output_transverse_squared":str(xy2),"output_purity":str(purity),
      "reverse_order_z":str(rev),"order_trace_distance_squared":str((oz-rev)**2/4),"pairwise_ratio_squared_bounds":[str(r*r),str(r)],
      "scope":"isolated same-axis one-qubit mathematical channel composition"}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("worksheet",type=Path);a=p.parse_args()
    try:
        with a.worksheet.open("rb") as f:b=f.read(100001)
        if len(b)>100000:raise ValueError("oversize input")
        print(json.dumps(solve(json.loads(b)),sort_keys=True,indent=2))
    except (ValueError,OSError,KeyError,TypeError,ArithmeticError,RecursionError) as e:p.exit(2,str(e)+"\n")
if __name__=="__main__":main()
