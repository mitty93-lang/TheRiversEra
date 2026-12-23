"""Exact fictional passive thermal-store accounting with interval retention and rate limits."""
import argparse,json
from pathlib import Path
from fractions import Fraction as F
from heatbuffer import Material,read_text,no_duplicate_keys
def rational(x):
    if type(x) not in (int,float):raise ValueError("numeric fields required")
    return F(str(x))
def solve(d):
    if type(d)is not dict or set(d)!={"material","initial_wh","intervals"}:raise ValueError("invalid worksheet")
    m=d["material"];Material.parse(m);v={k:rational(x) for k,x in m.items()}
    cap=v["mass_kg"]*(v["solid_cp_j_kg_k"]*(v["transition_c"]-v["min_c"])+v["latent_j_kg"]+v["liquid_cp_j_kg_k"]*(v["max_c"]-v["transition_c"]))/3600
    initial=d["initial_wh"] if isinstance(d["initial_wh"],F) else rational(d["initial_wh"]);stock=initial;steps=d["intervals"]
    if not 0<=stock<=cap or type(steps)is not list or not 1<=len(steps)<=1440:raise ValueError("invalid initial or duration")
    rows=[];loss=spill=unmet=accepted=delivered=F(0);elapsed=0
    for s in steps:
        if type(s)is not dict or set(s)!={"minutes","net_w","retention","charge_limit_w","delivery_limit_w"}:raise ValueError("invalid interval")
        dt=s["minutes"]
        if type(dt)is not int or not 1<=dt<=1440:raise ValueError("invalid minutes")
        w,r,ch,dis=map(rational,(s["net_w"],s["retention"],s["charge_limit_w"],s["delivery_limit_w"]))
        if not 0<=r<=1 or min(ch,dis)<0 or max(abs(w),ch,dis)>10**12:raise ValueError("invalid interval assumption")
        lost=stock*(1-r);stock-=lost;loss+=lost
        request=w*dt/60
        a=b=F(0)
        if request>=0:a=min(request,ch*dt/60,cap-stock);stock+=a;accepted+=a;spill+=request-a
        else:b=min(-request,dis*dt/60,stock);stock-=b;delivered+=b;unmet+=-request-b
        elapsed+=dt;rows.append({"end_minute":elapsed,"remaining_wh":str(stock),"retention_loss_wh":str(lost),"accepted_wh":str(a),"delivered_wh":str(b)})
    if elapsed!=1440:raise ValueError("must total one day")
    if initial+accepted!=stock+loss+delivered:raise ArithmeticError("balance mismatch")
    return {"schema":"heatbuffer.retention-rate.v1","capacity_wh":str(cap),"final_wh":str(stock),"accepted_wh":str(accepted),"delivered_wh":str(delivered),"retention_loss_wh":str(loss),"spilled_wh":str(spill),"unmet_wh":str(unmet),"intervals":rows,"scope":"fictional thermal energy bookkeeping, not equipment qualification"}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("worksheet",type=Path);a=p.parse_args()
    try:print(json.dumps(solve(json.loads(read_text(a.worksheet),object_pairs_hook=no_duplicate_keys)),indent=2,sort_keys=True))
    except (OSError,ValueError,KeyError,TypeError,ArithmeticError,RecursionError) as e:p.exit(2,str(e)+"\n")
if __name__=="__main__":main()
