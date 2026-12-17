"""Cyclic storage procurement under unknown bounded contiguous tie outage."""
from itertools import product
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from tie_partition import model

def solve(rows,storage_options,outage_starts,max_duration):
    h=len(rows)
    if not 1<=h<=7 or type(max_duration)is not int or not 0<=max_duration<=h:raise ValueError("invalid horizon")
    if len(set(outage_starts))!=len(outage_starts) or any(type(t)is not int or not 0<=t<h for t in outage_starts):raise ValueError("invalid onset")
    if len(storage_options)!=2 or any(not 1<=len(s)<=4 for s in storage_options):raise ValueError("invalid menu")
    for s in storage_options:
        if len(set(a for a,c in s))!=len(s) or any(type(a)is not int or not 0<=a<=4 or type(c)is not int or not 0<=c<=999 for a,c in s):raise ValueError("invalid option")
    results=[]
    for bound in range(max_duration+1):
        calendar=[(-1,0)]+[(s,d) for s in sorted(outage_starts) for d in range(1,min(bound,h-s)+1)]
        g=[[list(r[:4])+[0 if s<=t<s+d else r[4]] for t,r in enumerate(rows)] for s,d in calendar]
        part=[]
        for t in range(h):
            hist=[tuple(tuple(r) for r in p[:t+1]) for p in g]
            part.append([hist.index(p) for p in hist])
        choices=[]
        for (a,c),(b,d) in product(*storage_options):
            z=model([a,b],g,part)["staged"]
            if z is not None:choices.append(dict(cost=c+d,capacity=[a,b],peak=z["peak"],policy=z))
        frontier=[]
        for point in sorted(choices,key=lambda q:(q["cost"],q["peak"],q["capacity"])):
            if not frontier or point["peak"]<frontier[-1]["peak"]:frontier.append(point)
        results.append(dict(max_outage=bound,calendars=calendar,frontier=frontier))
    return dict(results=results)

if __name__=="__main__":
    try:
        with open(sys.argv[1],"rb") as f:d=json.loads(f.read(65000))
        if set(d)!={"rows","storage_options","outage_starts","max_duration"}:raise ValueError("unexpected fields")
        print(json.dumps(solve(**d),sort_keys=True))
    except (ValueError,TypeError,IndexError,KeyError,OSError) as e:raise SystemExit(str(e))
