"""Calculate exact union, gaps and overlap depth of declared half-open spans."""
import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import sys

def unique(pairs):
    out={}
    for k,v in pairs:
        if k in out:raise ValueError("duplicate field")
        out[k]=v
    return out

def analyze(d):
    if not isinstance(d,dict) or set(d)!={"window","spans"}:raise ValueError("expected window and spans")
    def pair(x):
        if not isinstance(x,list) or len(x)!=2 or any(type(y) is not int or abs(y)>10**12 for y in x) or x[0]>=x[1]:
            raise ValueError("expected increasing bounded endpoint integers")
        return x
    lo,hi=pair(d["window"])
    spans=d["spans"]
    if not isinstance(spans,list) or len(spans)>10000:raise ValueError("expected up to 10,000 spans")
    events=defaultdict(int,{lo:0,hi:0})
    outside=clipped=0
    for x in spans:
        a,b=pair(x)
        x,y=max(a,lo),min(b,hi)
        if x>=y:outside+=1;continue
        if (a,b)!=(x,y):clipped+=1
        events[x]+=1;events[y]-=1
    active=0;previous=lo
    groups=[]
    for t in sorted(events):
        if t>previous:
            if groups and groups[-1][2]==active:groups[-1][1]=t
            else:groups.append([previous,t,active])
        active+=events[t];previous=t
    occupied=sum(b-a for a,b,c in groups if c)
    return dict(schema="athos.spanproof.v1",window=[lo,hi],segments=groups,
                covered_units=occupied,gap_units=hi-lo-occupied,
                overlapping_units=sum(b-a for a,b,c in groups if c>1),
                peak_concurrency=max(c for _,_,c in groups),outside_spans=outside,clipped_spans=clipped)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("scenario",type=Path)
    a=p.parse_args()
    try:
        with a.scenario.open("rb") as f:raw=f.read((2<<20)+1)
        if len(raw)>2<<20:raise ValueError("input exceeds 2 MiB")
        result=analyze(json.loads(raw.decode("utf-8"),object_pairs_hook=unique))
        result["input_sha256"]=hashlib.sha256(raw).hexdigest()
    except (ValueError,OSError,RecursionError) as exc:
        print(f"Cannot inspect spans: {exc}",file=sys.stderr);return 2
    print(json.dumps(result,indent=2,sort_keys=True))
    return 0
if __name__=="__main__":sys.exit(main())
