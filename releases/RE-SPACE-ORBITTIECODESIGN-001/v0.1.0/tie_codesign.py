"""Exact cost/peak co-design for installed storage and fault-tolerant observations."""
from itertools import product
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from tie_signal_domains import solve as reports

def solve(profiles,offers,storage_options,fault):
    if len(storage_options)!=2 or any(not 1<=len(s)<=4 for s in storage_options):raise ValueError("invalid options")
    for menu in storage_options:
        if any(len(q)!=2 or type(q[0]) is not int or not 0<=q[0]<=4 or type(q[1]) is not int or not 0<=q[1]<=999 for q in menu):raise ValueError("invalid capacity or price")
        if len(set(q[0] for q in menu))!=len(menu):raise ValueError("duplicate capacity")
    C=[]
    for a,b in product(*storage_options):
        cap=[a[0],b[0]]; purchase=a[1]+b[1]
        for r in reports(cap,profiles,offers,fault)["frontier"]:
            C.append(dict(total_cost=purchase+r["cost"],storage_cost=purchase,report_cost=r["cost"],
                          capacity=cap,peak=r["peak"],offers=r["offers"],policy=r["policy"],branches=r["branches"]))
    frontier=[]
    for row in sorted(C,key=lambda d:(d["total_cost"],d["peak"],d["storage_cost"],d["capacity"],d["offers"])):
        if not frontier or row["peak"]<frontier[-1]["peak"]:frontier.append(row)
    return dict(frontier=frontier,storage_pairs=len(storage_options[0])*len(storage_options[1]),fault=fault)

if __name__=="__main__":
    try:
        with open(sys.argv[1],"rb") as f:d=json.loads(f.read(65000))
        if set(d)!={"profiles","offers","storage_options","fault"}:raise ValueError("unexpected fields")
        print(json.dumps(solve(**d),sort_keys=True))
    except (ValueError,TypeError,IndexError,KeyError,OSError) as e:raise SystemExit(str(e))
