"""Exact procurement under independent or exclusive modeled outages."""
from itertools import product
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from tie_partition import model

def solve(profiles,offers,storage_options,tie_fault_slots,mode):
    k=len(profiles);h=len(profiles[0]);n=len(offers)
    if not 2<=k<=4 or not 1<=h<=6 or n>4 or mode not in ("exclusive","joint"):raise ValueError("invalid dimensions or mode")
    if not 1<=len(tie_fault_slots)<=3 or len(set(tie_fault_slots))!=len(tie_fault_slots) or any(type(x)is not int or not 0<=x<h for x in tie_fault_slots):raise ValueError("invalid outage slots")
    if len(storage_options)!=2 or any(not 1<=len(x)<=3 for x in storage_options):raise ValueError("invalid capacity menus")
    for m in storage_options:
        if len(set(a for a,c in m))!=len(m) or any(type(a)is not int or not 0<=a<=4 or type(c)is not int or not 0<=c<=999 for a,c in m):raise ValueError("invalid capacity option")
    for t,c,d,L in offers:
        if type(t)is not int or not 0<=t<h or type(c)is not int or not 1<=c<=999 or type(d)is not int or not 0<=d<n or len(L)!=k or any(type(x)is not int or not 0<=x<k for x in L):raise ValueError("invalid offer")
    rows=[]
    for mask,(a,b) in product(product((0,1),repeat=n),product(*storage_options)):
        ids=[i for i,x in enumerate(mask) if x]; cap=[a[0],b[0]]
        domains=sorted({offers[i][2] for i in ids})
        ev=[(j,d,z) for j,d,z in product(range(k),[-1,*domains],[-1,*sorted(tie_fault_slots)]) if mode=="joint" or d==-1 or z==-1]
        g=[[list(x[:4])+[x[4] if t!=z else 0] for t,x in enumerate(profiles[j])] for j,d,z in ev]
        P=[]
        for t in range(h):
            histories=[tuple(tuple(x) for x in g[i][:t+1])+tuple(-1 if offers[p][2]==d else offers[p][3][j] for p in ids if offers[p][0]<=t) for i,(j,d,z) in enumerate(ev)]
            P.append([histories.index(x) for x in histories])
        v=model(cap,g,P)["staged"]
        if v is not None:
            s=a[1]+b[1]; c=sum(offers[i][1] for i in ids)
            rows.append(dict(total_cost=s+c,storage_cost=s,offer_cost=c,offers=ids,capacity=cap,peak=v["peak"],branches=ev,policy=v))
    F=[]
    for row in sorted(rows,key=lambda r:(r["total_cost"],r["peak"],r["capacity"],r["offers"])):
        if not F or row["peak"]<F[-1]["peak"]:F.append(row)
    return dict(mode=mode,frontier=F,examined_designs=2**n*len(storage_options[0])*len(storage_options[1]))

if __name__=="__main__":
    try:
        with open(sys.argv[1],"rb") as f:d=json.loads(f.read(65000))
        if set(d)!={"profiles","offers","storage_options","tie_fault_slots","mode"}:raise ValueError("unexpected fields")
        print(json.dumps(solve(**d),sort_keys=True))
    except (ValueError,TypeError,IndexError,KeyError,OSError) as e:raise SystemExit(str(e))
