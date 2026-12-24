"""Exact finite classroom Markov-chain occupancy and first-arrival workbook."""
import argparse,json
from pathlib import Path
from fractions import Fraction as F
from chainmark import solve,distribution

def workbook(cfg):
    if not isinstance(cfg,dict) or set(cfg)!={"chain","targets"}:raise ValueError("expected chain and targets")
    x=cfg["chain"];baseline=solve(x);names=baseline["states"];n=len(names)
    targets=cfg["targets"]
    if not isinstance(targets,list) or not 1<=len(targets)<=n or any(not isinstance(s,str) or s not in names for s in targets) or len(set(targets))!=len(targets):raise ValueError("expected distinct declared target states")
    tset={names.index(t) for t in targets};rows=[distribution(r,n) for r in x["transition"]]
    p=[F(v) for v in baseline["rows_by_step"][0]]
    hits=[sum((p[i] for i in tset),F(0))]
    alive=[F(0) if i in tset else p[i] for i in range(n)]
    survival=[sum(alive)]
    trans=[[F(0) for _ in names] for _ in names]
    occ=[F(0) for _ in names]
    unseen=[]
    for t,row in enumerate(baseline["rows_by_step"]):
        p=list(map(F,row))
        for i in range(n):occ[i]+=p[i]
        unseen.append([str(v) for v in alive])
        if t==x["steps"]:break
        for i in range(n):
            for j in range(n):trans[i][j]+=p[i]*rows[i][j]
        evolved=[sum((alive[i]*rows[i][j] for i in range(n)),F(0)) for j in range(n)]
        hits.append(sum((evolved[i] for i in tset),F(0)))
        alive=[F(0) if i in tset else evolved[i] for i in range(n)]
        survival.append(sum(alive))
    cdf=[];acc=F(0)
    for h in hits:acc+=h;cdf.append(str(acc))
    return {"baseline":baseline,"targets":targets,"expected_sampled_visits_including_start":list(map(str,occ)),"expected_transition_counts":[list(map(str,row)) for row in trans],"first_arrival_by_step":list(map(str,hits)),"arrival_cdf":cdf,"survival_by_step":list(map(str,survival)),"unarrived_state_mass_by_step":unseen,"conditional_mean_arrival_step":str(sum((i*h for i,h in enumerate(hits)),F(0))/acc) if acc else None}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("workbook",type=Path);a=p.parse_args()
    try:
        with a.workbook.open("rb") as f:raw=f.read(65537)
        if len(raw)>65536:raise ValueError("workbook exceeds 64 KiB")
        print(json.dumps(workbook(json.loads(raw)),indent=2,sort_keys=True))
    except (OSError,ValueError,KeyError,TypeError,ZeroDivisionError,RecursionError) as e:p.exit(2,f"workbook error: {e}\n")
if __name__=="__main__":main()
