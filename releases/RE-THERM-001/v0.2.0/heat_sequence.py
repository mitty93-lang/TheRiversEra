"""Multi-day exact HeatBuffer retention and rate accounting."""
import argparse,json
from pathlib import Path
from fractions import Fraction as F
from heatbuffer import read_text,no_duplicate_keys
from heat_retention import solve,rational
KEYS=("accepted_wh","delivered_wh","retention_loss_wh","spilled_wh","unmet_wh")
def sequence(d):
    if type(d) is not dict or set(d)!={"material","initial_wh","days"}:
        raise ValueError("material, initial_wh and days required")
    days=d["days"]
    if type(days) is not list or not 1<=len(days)<=31:
        raise ValueError("supply one to 31 days")
    if any(type(day) is not list for day in days) or sum(map(len,days))>240:
        raise ValueError("maximum 240 intervals across all days")
    # Limit denominator growth and reject nonfinite inputs before evaluation.
    for day in days:
        for row in day:
            if type(row) is not dict:raise ValueError("invalid interval")
            for k,v in row.items():
                if k!="minutes" and rational(v).denominator>1000:
                    raise ValueError("interval numeric denominator exceeds 1000")
    initial=stock=rational(d["initial_wh"])
    total={k:F(0) for k in KEYS};rows=[]
    for i,day in enumerate(days,1):
        r=solve({"material":d["material"],"initial_wh":stock,"intervals":day})
        end=F(r["final_wh"])
        for k in KEYS:total[k]+=F(r[k])
        rows.append({"day":i,"initial_wh":str(stock),**{k:r[k] for k in KEYS},"final_wh":str(end)})
        stock=end
    if initial+total["accepted_wh"]!=stock+total["delivered_wh"]+total["retention_loss_wh"]:
        raise ArithmeticError("cumulative balance mismatch")
    return {"schema":"heatbuffer.retention-sequence.v1","capacity_wh":r["capacity_wh"],
            "initial_wh":str(initial),"final_wh":str(stock),
            **{k:str(v) for k,v in total.items()},"days":rows,
            "scope":"fictional passive thermal accounting; not equipment qualification"}
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("worksheet",type=Path);a=p.parse_args()
    try:print(json.dumps(sequence(json.loads(read_text(a.worksheet),object_pairs_hook=no_duplicate_keys)),indent=2,sort_keys=True))
    except (OSError,ValueError,KeyError,TypeError,ArithmeticError,RecursionError) as e:p.exit(2,str(e)+"\n")
if __name__=="__main__":main()
