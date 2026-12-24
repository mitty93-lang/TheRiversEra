"""Exact educational longitudinal envelope over permutations of isolated qubit maps."""
import argparse,json
from pathlib import Path
from fractions import Fraction as F
from receiver_contraction import rational
from receiver_composition import solve as composition
def solve(d):
    # Perform original input and state validation.
    original=composition(d);ch=d["channels"]
    ascending=sorted(range(len(ch)),key=lambda i:(rational(ch[i]["ground_weight"]),i))
    descending=sorted(range(len(ch)),key=lambda i:(-rational(ch[i]["ground_weight"]),i))
    def evaluate(order):
        return composition({"state":d["state"],"channels":[ch[i] for i in order]})
    lo,hi=evaluate(descending),evaluate(ascending)
    a,b=F(lo["output_z"]),F(hi["output_z"])
    if not a<=F(original["output_z"])<=b or lo["transverse_scale_squared"]!=hi["transverse_scale_squared"]:raise ArithmeticError("envelope mismatch")
    return {"schema":"staterelay.receiver-order-envelope.v1","input_order_z":original["output_z"],
             "min_z":str(a),"max_z":str(b),"min_order":descending,"max_order":ascending,
             "z_width":str(b-a),"max_order_trace_distance_squared":str((b-a)**2/4),
             "common_transverse_scale_squared":hi["transverse_scale_squared"],
             "scope":"isolated same-axis educational mathematical channel permutations"}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("worksheet",type=Path);a=p.parse_args()
    try:
        with a.worksheet.open("rb") as f:b=f.read(100001)
        if len(b)>100000:raise ValueError("oversize")
        print(json.dumps(solve(json.loads(b)),sort_keys=True,indent=2))
    except (ValueError,OSError,TypeError,KeyError,ArithmeticError,RecursionError) as e:p.exit(2,str(e)+"\n")
if __name__=="__main__":main()
