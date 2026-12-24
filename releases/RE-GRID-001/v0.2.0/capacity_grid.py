"""Exact worksheet comparison of capacity alternatives in the passive HomeGrid model."""
import argparse,json
from pathlib import Path
from shortfall import f
from deadline_joint import solve as joint
def solve(d):
    if type(d)is not dict or set(d)!={"worksheet","checkpoints","capacities_kwh"}:raise ValueError("invalid worksheet")
    w=d["worksheet"];cs=d["capacities_kwh"]
    if type(cs)is not list or not 1<=len(cs)<=64:raise ValueError("capacity count")
    mapping={f(x):x for x in cs};values=sorted(map(f,cs));base=w["battery"];reserve=f(base["reserve"])
    if len(set(values))!=len(values) or any(x<reserve or x<=0 or x>10**12 for x in values):raise ValueError("distinct valid capacities required")
    if len(values)*len(w["intervals"])*len(d["checkpoints"])>20000:raise ValueError("workload limit")
    out=[]
    for cap in values:
        b={**base,"capacity":mapping[cap],"initial":base["reserve"]}
        r=joint({"worksheet":{**w,"battery":b},"checkpoints":d["checkpoints"]})
        out.append({"capacity_kwh":str(cap),"status":r["status"],"robust_initial_interval":r["robust_initial_interval"],"binding_lower":r["binding_lower"],"binding_upper":r["binding_upper"],"individually_impossible":r["individually_impossible"]})
    ok=[x for x in out if x["status"]=="feasible"]
    return {"schema":"homegrid.capacity-grid.v1","minimum_feasible_sampled_capacity_kwh":ok[0]["capacity_kwh"] if ok else None,"alternatives":out,"scope":"fictional passive worksheet; discrete supplied capacity alternatives only"}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("worksheet",type=Path);a=p.parse_args()
    try:
        with a.worksheet.open("rb") as f:b=f.read(2000001)
        if len(b)>2000000:raise ValueError("oversize")
        print(json.dumps(solve(json.loads(b)),indent=2,sort_keys=True))
    except (OSError,ValueError,TypeError,KeyError,ArithmeticError,RecursionError) as e:p.exit(2,str(e)+"\n")
if __name__=="__main__":main()
